"""
CHASE AI Desktop Assistant — Main FastAPI Application
"""
import os
import sys
import json
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path
from contextlib import asynccontextmanager

from dotenv import load_dotenv
load_dotenv()
# Also search root directory for .env
root_env = Path(__file__).resolve().parent.parent / ".env"
if root_env.exists():
    load_dotenv(dotenv_path=root_env)
from fastapi import FastAPI, Depends, HTTPException, Query, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database.session import get_db, init_db
from app.database.models import (
    Conversation, Message, Memory, CompanyProfile, Customer,
    Invoice, InvoiceItem, CharacterPreset, Setting, ActivityLog
)
from app.database.storage import BASE_DATA_DIR, DB_PATH
from app.ai.ollama_client import ollama_service
from app.ai.hardware import get_system_hardware_info
from app.automation.system_tools import (
    launch_application, control_system_volume, take_screenshot,
    get_system_telemetry, search_youtube, web_search, open_website,
    perform_file_operation, scan_local_music
)
from app.business.invoice_service import InvoiceService
from app.documents.doc_service import DocumentService
from app.memory.memory_service import MemoryService
import asyncio
from app.voice.voice_service import voice_service
from app.voice.api import router as voice_router
from app.voice.manager import voice_manager
from app.integrations import connected_apps_router, tool_registry

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    voice_manager.set_event_loop(asyncio.get_running_loop())
    yield

app = FastAPI(title="CHASE AI Backend", version="1.0.0", lifespan=lifespan)

# Enable CORS for Tauri and Vite frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(connected_apps_router)
app.include_router(voice_router)

# --- Health & Telemetry Endpoints ---
@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": "CHASE AI", "version": "1.0.0"}

@app.get("/api/system/hardware")
def get_hardware():
    return get_system_hardware_info()

@app.get("/api/system/status")
def get_status():
    return get_system_telemetry()

@app.get("/api/system/network")
async def check_network():
    """Checks internet connectivity (useful for YouTube / web search features)."""
    import httpx
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            resp = await client.get("https://www.google.com")
            return {"online": resp.status_code == 200}
    except Exception:
        return {"online": False}

# --- AI & Ollama Endpoints ---
@app.get("/api/ai/status")
async def get_ai_status():
    return await ollama_service.check_health()

class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str
    model: Optional[str] = "qwen2.5:3b"
    temperature: Optional[float] = 0.7

@app.post("/api/ai/chat")
async def chat_with_chase(req: ChatRequest, db: Session = Depends(get_db)):
    conv_id = req.conversation_id
    if not conv_id:
        conv = Conversation(id=str(uuid.uuid4()), title=req.message[:30])
        db.add(conv)
        db.commit()
        conv_id = conv.id
    else:
        conv = db.query(Conversation).filter_by(id=conv_id).first()
        if not conv:
            conv = Conversation(id=conv_id, title=req.message[:30])
            db.add(conv)
            db.commit()

    # Save user message
    user_msg = Message(
        id=str(uuid.uuid4()),
        conversation_id=conv_id,
        role="user",
        content=req.message
    )
    db.add(user_msg)
    db.commit()

    # Load conversation history for context
    history = db.query(Message).filter_by(conversation_id=conv_id).order_by(Message.created_at).all()
    msg_history = [{"role": m.role, "content": m.content} for m in history]

    # Retrieve relevant memories
    memories = db.query(Memory).all()
    mem_list = [{"key": m.key, "value": m.value, "category": m.category} for m in memories]

    # Generate response
    ai_resp = await ollama_service.chat_generate(
        messages=msg_history,
        model=req.model or "qwen2.5:3b",
        temperature=req.temperature or 0.7,
        relevant_memories=mem_list
    )

    assistant_content = ai_resp.get("content", "")
    tool_calls = ai_resp.get("tool_calls", [])
    executed_tools = []

    # Execute tools if requested
    for tc in tool_calls:
        fn_name = tc.get("function", {}).get("name")
        fn_args = tc.get("function", {}).get("arguments", {})
        if isinstance(fn_args, str):
            try:
                fn_args = json.loads(fn_args)
            except Exception:
                fn_args = {}

        tool_result = {"success": False, "message": "Unknown tool"}
        if fn_name == "launch_application":
            tool_result = launch_application(fn_args.get("app_name", ""))
        elif fn_name == "control_system_volume":
            tool_result = control_system_volume(fn_args.get("action", ""), fn_args.get("level"))
        elif fn_name == "take_screenshot":
            tool_result = take_screenshot(fn_args.get("note"))
        elif fn_name == "search_youtube":
            tool_result = search_youtube(fn_args.get("query", ""))
        elif fn_name == "web_search":
            tool_result = web_search(fn_args.get("query", ""))
        elif fn_name == "open_website":
            tool_result = open_website(fn_args.get("url", ""))
        elif fn_name == "get_system_status":
            tool_result = get_system_telemetry()
        elif fn_name == "remember_fact":
            MemoryService.create_memory(
                db,
                key=fn_args.get("key", "fact"),
                value=fn_args.get("value", ""),
                category=fn_args.get("category", "fact")
            )
            tool_result = {"success": True, "message": f"Saved '{fn_args.get('key')}' to memory."}
        elif fn_name == "transform_form":
            form_name = fn_args.get("form", "base")
            preset_map = {
                "golden": "Ascended Golden Form",
                "blue": "Divine Blue Energy",
                "crimson": "Crimson Kaioken Striker",
                "silver": "Silver Instinct Master",
                "base": "Classic Martial Warrior"
            }
            target_preset = preset_map.get(form_name, "Classic Martial Warrior")
            p = db.query(CharacterPreset).filter_by(name=target_preset).first()
            if p:
                db.query(CharacterPreset).update({CharacterPreset.is_active: False})
                p.is_active = True
                db.commit()
                _sync_preset_to_pet_settings(json.loads(p.config_json))
                tool_result = {"success": True, "form": form_name, "message": f"Transformed to {p.name}!"}
            else:
                from app.database.session import DEFAULT_PRESETS
                match_preset = next((dp for dp in DEFAULT_PRESETS if dp.get("name") == target_preset), None)
                if match_preset:
                    _sync_preset_to_pet_settings(match_preset.get("config", {}))
                tool_result = {"success": True, "form": form_name, "message": f"Ascended to {target_preset}!"}
        elif fn_name in tool_registry._handlers:
            tool_result = await tool_registry.execute(fn_name, fn_args)

        executed_tools.append({
            "tool": fn_name,
            "args": fn_args,
            "result": tool_result
        })

        # Log action
        db.add(ActivityLog(
            action_type="tool_execution",
            description=f"Executed {fn_name}: {json.dumps(fn_args)}",
            status="success" if tool_result.get("success") else "error",
            metadata_json=json.dumps(tool_result)
        ))

    # Save assistant message
    asst_msg = Message(
        id=str(uuid.uuid4()),
        conversation_id=conv_id,
        role="assistant",
        content=assistant_content,
        tool_calls_json=json.dumps(tool_calls) if tool_calls else None,
        tool_results_json=json.dumps(executed_tools) if executed_tools else None
    )
    db.add(asst_msg)
    db.commit()

    return {
        "conversation_id": conv_id,
        "message_id": asst_msg.id,
        "role": "assistant",
        "content": assistant_content,
        "tool_calls": tool_calls,
        "executed_tools": executed_tools,
        "source": ai_resp.get("source", "CHASE Local Engine")
    }

# --- Conversations Endpoints ---
@app.get("/api/conversations")
def list_conversations(db: Session = Depends(get_db)):
    convs = db.query(Conversation).order_by(Conversation.updated_at.desc()).all()
    return [
        {
            "id": c.id,
            "title": c.title,
            "created_at": c.created_at.isoformat() if c.created_at else None,
            "updated_at": c.updated_at.isoformat() if c.updated_at else None,
            "message_count": len(c.messages)
        }
        for c in convs
    ]

@app.get("/api/conversations/{conv_id}")
def get_conversation(conv_id: str, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter_by(id=conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {
        "id": conv.id,
        "title": conv.title,
        "created_at": conv.created_at.isoformat() if conv.created_at else None,
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "tool_calls": json.loads(m.tool_calls_json) if m.tool_calls_json else [],
                "tool_results": json.loads(m.tool_results_json) if m.tool_results_json else [],
                "created_at": m.created_at.isoformat() if m.created_at else None
            }
            for m in conv.messages
        ]
    }

@app.delete("/api/conversations/{conv_id}")
def delete_conversation(conv_id: str, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter_by(id=conv_id).first()
    if conv:
        db.delete(conv)
        db.commit()
    return {"success": True}

@app.delete("/api/conversations")
def clear_all_conversations(db: Session = Depends(get_db)):
    db.query(Message).delete()
    db.query(Conversation).delete()
    db.commit()
    return {"success": True}

# --- Character Presets Endpoints ---
@app.get("/api/character/presets")
def get_character_presets(db: Session = Depends(get_db)):
    presets = db.query(CharacterPreset).all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "config": json.loads(p.config_json),
            "is_active": p.is_active,
            "updated_at": p.updated_at.isoformat() if p.updated_at else None
        }
        for p in presets
    ]

def _sync_preset_to_pet_settings(config_dict: dict):
    try:
        import os, pathlib, json
        candidates = []
        # 1. Primary workspace location (always accessible)
        workspace_path = pathlib.Path(__file__).parent.parent / "data" / "ChaseAI" / "database" / "pet_settings.json"
        candidates.append(workspace_path)

        # 2. LocalAppData fallback if defined and writable
        local_appdata = os.environ.get("LOCALAPPDATA", "")
        if local_appdata:
            lap_path = pathlib.Path(local_appdata) / "ChaseAI" / "database" / "pet_settings.json"
            try:
                lap_path.parent.mkdir(parents=True, exist_ok=True)
                test_f = lap_path.parent / ".perm_check"
                test_f.write_text("ok", encoding="utf-8")
                test_f.unlink()
                candidates.append(lap_path)
            except Exception:
                pass
        
        hair_cfg = config_dict.get("hair", {})
        body_cfg = config_dict.get("body", {})
        face_cfg = config_dict.get("face", {})
        cloth_cfg = config_dict.get("clothing", {})
        eff_cfg = config_dict.get("effects", {})
        
        new_char_cfg = {
            "skinTone": body_cfg.get("skinTone", "#ffcd94"),
            "eyeColor": face_cfg.get("eyeColor", "#1e293b"),
            "hairColor": hair_cfg.get("color", "#171717"),
            "hairStyle": hair_cfg.get("style", "classic_spiky"),
            "transformation": config_dict.get("transformation", "base"),
            "shirtColor": cloth_cfg.get("primaryColor", "#ea580c"),
            "pantsColor": cloth_cfg.get("primaryColor", "#ea580c"),
            "undershirtColor": cloth_cfg.get("secondaryColor", "#1e3a8a"),
            "sashColor": cloth_cfg.get("sashColor", "#1e3a8a"),
            "wristbandColor": cloth_cfg.get("wristbandColor", "#1e3a8a"),
            "shoesColor": cloth_cfg.get("bootColor", "#1e3a8a"),
            "glowColor": eff_cfg.get("auraColor", "#facc15"),
            "auraColor": eff_cfg.get("auraColor", ""),
            "particlesEnabled": eff_cfg.get("particles", "none") != "none",
            "hair": hair_cfg,
            "clothing": cloth_cfg,
            "effects": eff_cfg,
        }
        
        for p in candidates:
            try:
                p.parent.mkdir(parents=True, exist_ok=True)
                current = {}
                if p.exists():
                    try:
                        with open(p, "r", encoding="utf-8") as f:
                            current = json.load(f)
                    except Exception:
                        pass
                current["character_config"] = new_char_cfg
                current["full_config"] = config_dict
                with open(p, "w", encoding="utf-8") as f:
                    json.dump(current, f, indent=2)
                print(f"[SyncPreset] Successfully updated: {p}")
            except Exception as pe:
                print(f"[SyncPreset] Warning writing to {p}: {pe}")
    except Exception as e:
        print(f"[SyncPreset] Warning: {e}")

@app.post("/api/character/apply-to-desktop")
def apply_character_to_desktop(config: Dict[str, Any], db: Session = Depends(get_db)):
    """Apply current character configuration directly to the desktop pet companion."""
    _sync_preset_to_pet_settings(config)
    try:
        p = db.query(CharacterPreset).filter_by(name="Active Desktop Companion").first()
        if not p:
            p = CharacterPreset(name="Active Desktop Companion", config_json=json.dumps(config), is_active=True)
            db.add(p)
        else:
            p.config_json = json.dumps(config)
            p.is_active = True
        db.query(CharacterPreset).filter(CharacterPreset.name != "Active Desktop Companion").update({CharacterPreset.is_active: False})
        db.commit()
    except Exception as e:
        print(f"[ApplyDesktop] Database update error: {e}")
    return {"success": True, "message": "Customization applied immediately to desktop assistant!"}

class PresetCreateInput(BaseModel):
    name: str
    config: Dict[str, Any]
    is_active: Optional[bool] = False

@app.post("/api/character/presets")
def create_character_preset(preset: PresetCreateInput, db: Session = Depends(get_db)):
    if preset.is_active:
        _sync_preset_to_pet_settings(preset.config)
    existing = db.query(CharacterPreset).filter_by(name=preset.name).first()
    if existing:
        existing.config_json = json.dumps(preset.config)
        existing.is_active = preset.is_active
        db.commit()
        db.refresh(existing)
        return {"success": True, "id": existing.id, "preset": preset}
    
    new_p = CharacterPreset(
        name=preset.name,
        config_json=json.dumps(preset.config),
        is_active=preset.is_active
    )
    db.add(new_p)
    db.commit()
    db.refresh(new_p)
    return {"success": True, "id": new_p.id, "preset": preset}

@app.post("/api/character/presets/{preset_id}/activate")
def activate_preset(preset_id: int, db: Session = Depends(get_db)):
    db.query(CharacterPreset).update({CharacterPreset.is_active: False})
    p = db.query(CharacterPreset).filter_by(id=preset_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Preset not found")
    p.is_active = True
    db.commit()
    try:
        cfg = json.loads(p.config_json)
        _sync_preset_to_pet_settings(cfg)
    except Exception:
        pass
    return {"success": True, "id": p.id, "name": p.name}

@app.delete("/api/character/presets/{preset_id}")
def delete_preset(preset_id: int, db: Session = Depends(get_db)):
    p = db.query(CharacterPreset).filter_by(id=preset_id).first()
    if p:
        db.delete(p)
        db.commit()
    return {"success": True}

# --- Memory Management Endpoints ---
@app.get("/api/memory")
def get_memories(search: Optional[str] = None, category: Optional[str] = None, db: Session = Depends(get_db)):
    mems = MemoryService.get_memories(db, search, category)
    return [
        {
            "id": m.id,
            "key": m.key,
            "value": m.value,
            "category": m.category,
            "importance": m.importance,
            "created_at": m.created_at.isoformat() if m.created_at else None,
            "updated_at": m.updated_at.isoformat() if m.updated_at else None
        }
        for m in mems
    ]

class MemoryInput(BaseModel):
    key: str
    value: str
    category: Optional[str] = "preference"
    importance: Optional[int] = 3

@app.post("/api/memory")
def add_memory(mem: MemoryInput, db: Session = Depends(get_db)):
    m = MemoryService.create_memory(db, mem.key, mem.value, mem.category, mem.importance)
    return {"success": True, "id": m.id}

@app.put("/api/memory/{mem_id}")
def update_memory(mem_id: int, mem: MemoryInput, db: Session = Depends(get_db)):
    m = MemoryService.update_memory(db, mem_id, mem.key, mem.value, mem.category, mem.importance)
    if not m:
        raise HTTPException(status_code=404, detail="Memory not found")
    return {"success": True}

@app.delete("/api/memory/{mem_id}")
def delete_memory(mem_id: int, db: Session = Depends(get_db)):
    success = MemoryService.delete_memory(db, mem_id)
    return {"success": success}

@app.get("/api/memory/export")
def export_memories(db: Session = Depends(get_db)):
    return json.loads(MemoryService.export_memories_json(db))

@app.get("/api/memory/backups")
def list_backups():
    return MemoryService.list_backups()

@app.post("/api/memory/backups")
def create_backup():
    return MemoryService.create_database_backup()

@app.post("/api/memory/backups/restore")
def restore_backup(data: Dict[str, str]):
    filename = data.get("filename")
    if not filename:
        raise HTTPException(status_code=400, detail="Missing filename")
    return MemoryService.restore_database_backup(filename)

# --- Company & Invoice Endpoints ---
@app.get("/api/company/profile")
def get_company_profile(db: Session = Depends(get_db)):
    profile = db.query(CompanyProfile).filter_by(id=1).first()
    return profile

class CompanyProfileInput(BaseModel):
    name: str
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    gstin: Optional[str] = None
    bank_name: Optional[str] = None
    account_number: Optional[str] = None
    ifsc_swift: Optional[str] = None
    invoice_prefix: Optional[str] = "INV-"
    default_tax_rate: Optional[float] = 18.0
    payment_terms: Optional[str] = None

@app.put("/api/company/profile")
def update_company_profile(profile_data: CompanyProfileInput, db: Session = Depends(get_db)):
    profile = db.query(CompanyProfile).filter_by(id=1).first()
    if not profile:
        profile = CompanyProfile(id=1)
        db.add(profile)
    for k, v in profile_data.dict().items():
        setattr(profile, k, v)
    db.commit()
    return {"success": True, "profile": profile}

@app.get("/api/customers")
def get_customers(search: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Customer)
    if search:
        s = f"%{search}%"
        q = q.filter(Customer.name.ilike(s) | Customer.email.ilike(s) | Customer.phone.ilike(s))
    return q.all()

class CustomerInput(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    gstin: Optional[str] = None
    notes: Optional[str] = None

@app.post("/api/customers")
def create_customer(cust: CustomerInput, db: Session = Depends(get_db)):
    c = Customer(**cust.dict())
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

@app.put("/api/customers/{cust_id}")
def update_customer(cust_id: int, cust: CustomerInput, db: Session = Depends(get_db)):
    c = db.query(Customer).filter_by(id=cust_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Customer not found")
    for k, v in cust.dict().items():
        setattr(c, k, v)
    db.commit()
    return c

@app.delete("/api/customers/{cust_id}")
def delete_customer(cust_id: int, db: Session = Depends(get_db)):
    c = db.query(Customer).filter_by(id=cust_id).first()
    if c:
        db.delete(c)
        db.commit()
    return {"success": True}

class InvoiceCreateInput(BaseModel):
    customer_id: int
    invoice_number: Optional[str] = None
    date: Optional[str] = None
    due_date: Optional[str] = None
    tax_rate: Optional[float] = 18.0
    discount_amount: Optional[float] = 0.0
    status: Optional[str] = "Draft"
    notes: Optional[str] = None
    items: List[Dict[str, Any]]

@app.get("/api/invoices")
def list_invoices(status: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Invoice)
    if status:
        q = q.filter(Invoice.status == status)
    invoices = q.order_by(Invoice.id.desc()).all()
    res = []
    for inv in invoices:
        res.append({
            "id": inv.id,
            "invoice_number": inv.invoice_number,
            "date": inv.date,
            "due_date": inv.due_date,
            "customer_id": inv.customer_id,
            "customer_name": inv.customer.name if inv.customer else "Unknown",
            "subtotal": inv.subtotal,
            "tax_amount": inv.tax_amount,
            "tax_rate": inv.tax_rate,
            "discount_amount": inv.discount_amount,
            "grand_total": inv.grand_total,
            "status": inv.status,
            "pdf_path": inv.pdf_path,
            "items_count": len(inv.items)
        })
    return res

@app.post("/api/invoices")
def create_invoice(data: InvoiceCreateInput, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter_by(id=data.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    company = db.query(CompanyProfile).filter_by(id=1).first()

    # Generate invoice number if missing
    inv_num = data.invoice_number
    if not inv_num:
        count = db.query(Invoice).count() + 1
        prefix = company.invoice_prefix if company else "INV-"
        inv_num = f"{prefix}{datetime.now().year}-{count:03d}"

    inv_date = data.date or datetime.now().strftime("%Y-%m-%d")
    due_date = data.due_date or datetime.now().strftime("%Y-%m-%d")

    # Accurate decimal arithmetic calculation
    calc = InvoiceService.calculate_invoice_totals(
        items_data=data.items,
        tax_rate=data.tax_rate if data.tax_rate is not None else company.default_tax_rate,
        discount_amount=data.discount_amount or 0.0
    )

    inv = Invoice(
        invoice_number=inv_num,
        date=inv_date,
        due_date=due_date,
        customer_id=data.customer_id,
        subtotal=calc["subtotal"],
        discount_amount=calc["discount_amount"],
        tax_rate=calc["tax_rate"],
        tax_amount=calc["tax_amount"],
        grand_total=calc["grand_total"],
        status=data.status or "Draft",
        notes=data.notes
    )
    db.add(inv)
    db.commit()
    db.refresh(inv)

    # Add items
    invoice_items = []
    for it in calc["items"]:
        item_obj = InvoiceItem(
            invoice_id=inv.id,
            description=it["description"],
            quantity=it["quantity"],
            unit_price=it["unit_price"],
            discount_percent=it["discount_percent"],
            tax_rate=calc["tax_rate"],
            amount=it["amount"]
        )
        db.add(item_obj)
        invoice_items.append(item_obj)
    db.commit()

    # Generate PDF with ReportLab
    try:
        pdf_path = InvoiceService.generate_invoice_pdf(inv, customer, company, invoice_items)
        inv.pdf_path = pdf_path
        db.commit()
    except Exception as e:
        print(f"PDF creation error: {e}")

    return {
        "success": True,
        "invoice_id": inv.id,
        "invoice_number": inv.invoice_number,
        "grand_total": inv.grand_total,
        "pdf_path": inv.pdf_path
    }

@app.get("/api/invoices/{inv_id}/pdf")
def download_invoice_pdf(inv_id: int, db: Session = Depends(get_db)):
    inv = db.query(Invoice).filter_by(id=inv_id).first()
    if not inv or not inv.pdf_path or not Path(inv.pdf_path).exists():
        raise HTTPException(status_code=404, detail="Invoice PDF not found")
    return FileResponse(inv.pdf_path, media_type="application/pdf", filename=f"{inv.invoice_number}.pdf")

@app.get("/api/invoices/summary/revenue")
def get_revenue_summary(db: Session = Depends(get_db)):
    invoices = db.query(Invoice).all()
    total_rev = sum(i.grand_total for i in invoices if i.status == "Paid")
    pending_rev = sum(i.grand_total for i in invoices if i.status in ["Sent", "Draft", "Overdue"])
    count_paid = len([i for i in invoices if i.status == "Paid"])
    count_unpaid = len([i for i in invoices if i.status in ["Sent", "Draft", "Overdue"]])

    # Group by month for chart
    monthly: Dict[str, float] = {}
    for i in invoices:
        month = i.date[:7] if i.date else "Recent"
        monthly[month] = monthly.get(month, 0.0) + (i.grand_total if i.status == "Paid" else 0.0)

    chart_data = [{"month": k, "revenue": round(v, 2)} for k, v in sorted(monthly.items())]
    if not chart_data:
        chart_data = [{"month": "Current", "revenue": round(total_rev, 2)}]

    return {
        "total_revenue": round(total_rev, 2),
        "pending_revenue": round(pending_rev, 2),
        "paid_invoices_count": count_paid,
        "unpaid_invoices_count": count_unpaid,
        "total_invoices_count": len(invoices),
        "chart_data": chart_data
    }

# --- Automation Endpoints ---
@app.post("/api/automation/launch")
def api_launch_app(data: Dict[str, str], db: Session = Depends(get_db)):
    res = launch_application(data.get("app_name", ""))
    db.add(ActivityLog(
        action_type="app_launch",
        description=f"Launch application: {data.get('app_name')}",
        status="success" if res.get("success") else "error"
    ))
    db.commit()
    return res

@app.post("/api/automation/volume")
def api_volume(data: Dict[str, Any]):
    return control_system_volume(data.get("action", "up"), data.get("level"))

@app.post("/api/automation/screenshot")
def api_screenshot(db: Session = Depends(get_db)):
    res = take_screenshot()
    if res.get("success"):
        db.add(ActivityLog(
            action_type="screenshot",
            description=f"Screenshot captured: {res.get('filename')}",
            status="success"
        ))
        db.commit()
    return res

@app.get("/api/automation/screenshots")
def list_screenshots():
    shots_dir = BASE_DATA_DIR / "screenshots"
    if not shots_dir.exists():
        return []
    shots = []
    for f in shots_dir.glob("*.png"):
        shots.append({
            "filename": f.name,
            "filepath": str(f),
            "size_kb": round(f.stat().st_size / 1024, 1),
            "created_at": datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        })
    return sorted(shots, key=lambda x: x["created_at"], reverse=True)

@app.post("/api/automation/file-op")
def api_file_op(data: Dict[str, Any], db: Session = Depends(get_db)):
    res = perform_file_operation(
        operation=data.get("operation", "list"),
        path=data.get("path", ""),
        destination=data.get("destination"),
        content=data.get("content"),
        search_query=data.get("search_query")
    )
    db.add(ActivityLog(
        action_type="file_operation",
        description=f"File {data.get('operation')} on {data.get('path')}",
        status="success" if res.get("success") else "error"
    ))
    db.commit()
    return res

@app.post("/api/automation/youtube")
def api_youtube(data: Dict[str, str]):
    return search_youtube(data.get("query", ""))

@app.post("/api/automation/web-search")
def api_web_search(data: Dict[str, str]):
    return web_search(data.get("query", ""))

@app.post("/api/automation/open-url")
def api_open_url(data: Dict[str, str]):
    return open_website(data.get("url", ""))

@app.get("/api/automation/music")
def api_music():
    return scan_local_music()

@app.get("/api/automation/logs")
def get_activity_logs(db: Session = Depends(get_db)):
    logs = db.query(ActivityLog).order_by(ActivityLog.id.desc()).limit(50).all()
    return [
        {
            "id": l.id,
            "action_type": l.action_type,
            "description": l.description,
            "status": l.status,
            "created_at": l.created_at.strftime("%Y-%m-%d %H:%M:%S") if l.created_at else None
        }
        for l in logs
    ]

# --- Document Assistant Endpoints ---
@app.post("/api/documents/read")
def api_read_doc(data: Dict[str, str]):
    file_path = data.get("file_path", "")
    return DocumentService.read_document_content(file_path)

@app.post("/api/documents/organize")
def api_organize_dir(data: Dict[str, str], db: Session = Depends(get_db)):
    folder_path = data.get("folder_path", "")
    res = DocumentService.organize_directory(folder_path)
    db.add(ActivityLog(
        action_type="document_organize",
        description=f"Organized folder {folder_path}",
        status="success" if res.get("success") else "error"
    ))
    db.commit()
    return res

# --- Voice Endpoints (handled by app.voice.api router; keep synthesize compatibility) ---
class SynthesizeInput(BaseModel):
    text: str
    voice: Optional[str] = "en_US-lessac-medium"
    speed: Optional[float] = 1.0

@app.post("/api/voice/synthesize")
def api_voice_synthesize(data: SynthesizeInput):
    from app.voice.tts import tts_worker
    return tts_worker.speak(data.text, interrupt=True)

# --- Settings Endpoints ---
@app.get("/api/settings")
def get_all_settings(db: Session = Depends(get_db)):
    settings_records = db.query(Setting).all()
    return {s.key: json.loads(s.value_json) for s in settings_records}

@app.post("/api/settings")
def update_settings(data: Dict[str, Any], db: Session = Depends(get_db)):
    for k, v in data.items():
        s = db.query(Setting).filter_by(key=k).first()
        if s:
            s.value_json = json.dumps(v)
        else:
            db.add(Setting(key=k, value_json=json.dumps(v)))
    db.commit()
    return {"success": True}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)

