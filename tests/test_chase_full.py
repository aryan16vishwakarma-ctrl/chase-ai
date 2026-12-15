"""
Comprehensive Integration Tests for CHASE AI Desktop Assistant.
Verifies backend, database, ReportLab PDF invoices, document reading,
memory management, automation tools, and local fallback AI intelligence.
"""
import os
import sys
import time
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(backend_dir))

def run_all_tests():
    print("=" * 60)
    print("  RUNNING CHASE INTEGRATION TEST SUITE")
    print("=" * 60)

    # 1. Database Initialization
    print("\n[TEST 1] Testing Database Initialization...")
    from app.database.session import init_db, SessionLocal
    from app.database.models import CompanyProfile, CharacterPreset, Customer, Invoice
    init_db()
    db = SessionLocal()
    comp = db.query(CompanyProfile).first()
    assert comp is not None, "Company profile not seeded!"
    presets = db.query(CharacterPreset).all()
    assert len(presets) >= 6, f"Expected at least 6 default presets, found {len(presets)}"
    print(f"-> SUCCESS: Database initialized! Company: '{comp.name}', Presets: {len(presets)}")

    # 2. Hardware Detection
    print("\n[TEST 2] Testing System Hardware & Model Recommendation...")
    from app.ai.hardware import get_system_hardware_info
    hw = get_system_hardware_info()
    assert "recommended_model" in hw
    print(f"-> SUCCESS: Hardware detected! Total RAM: {hw['total_ram_gb']} GB, Rec Model: {hw['recommended_model']}")

    # 3. System Telemetry & Automation Tools
    print("\n[TEST 3] Testing Safe Automation & Telemetry...")
    from app.automation.system_tools import get_system_telemetry, control_system_volume
    telemetry = get_system_telemetry()
    assert telemetry["success"] is True
    print(f"-> SUCCESS: Telemetry verified! CPU: {telemetry['cpu_usage']}%, RAM: {telemetry['ram_used_gb']}GB, Time: {telemetry['current_time']}")

    # 4. Invoice Calculation & ReportLab PDF Generation
    print("\n[TEST 4] Testing Exact Decimal Invoice Math & ReportLab PDF Generation...")
    from app.business.invoice_service import InvoiceService
    calc = InvoiceService.calculate_invoice_totals(
        items_data=[
            {"description": "AI Companion Architecture", "quantity": 1, "unit_price": 2500.0, "discount_percent": 10.0},
            {"description": "Minecraft 3D Voxel Rigging", "quantity": 2, "unit_price": 800.0, "discount_percent": 0.0}
        ],
        tax_rate=18.0,
        discount_amount=50.0
    )
    # Line 1: 2500 - 10% = 2250. Line 2: 1600. Subtotal = 3850.
    # Global disc: 50 -> Net = 3800. Tax 18% of 3800 = 684. Total = 4484.00.
    assert calc["subtotal"] == 3850.0, f"Subtotal mismatch: {calc['subtotal']}"
    assert calc["tax_amount"] == 684.0, f"Tax mismatch: {calc['tax_amount']}"
    assert calc["grand_total"] == 4484.0, f"Grand total mismatch: {calc['grand_total']}"
    print(f"-> Subtotal: ${calc['subtotal']}, Tax: ${calc['tax_amount']}, Grand Total: ${calc['grand_total']}")

    # Customer and Invoice model
    cust = Customer(name="Stark Labs", email="tony@stark.local", address="10880 Malibu Point")
    db.add(cust)
    db.commit()
    db.refresh(cust)

    from app.database.models import InvoiceItem
    inv_num = f"INV-STARK-{int(time.time())}"
    inv = Invoice(
        invoice_number=inv_num,
        date="2026-11-07",
        due_date="2026-11-22",
        customer_id=cust.id,
        subtotal=calc["subtotal"],
        discount_amount=calc["discount_amount"],
        tax_rate=calc["tax_rate"],
        tax_amount=calc["tax_amount"],
        grand_total=calc["grand_total"],
        status="Sent"
    )
    db.add(inv)
    db.commit()
    db.refresh(inv)

    items = [
        InvoiceItem(invoice_id=inv.id, description=it["description"], quantity=it["quantity"], unit_price=it["unit_price"], discount_percent=it["discount_percent"], amount=it["amount"])
        for it in calc["items"]
    ]
    pdf_path = InvoiceService.generate_invoice_pdf(inv, cust, comp, items)
    assert Path(pdf_path).exists() and Path(pdf_path).stat().st_size > 1000
    print(f"-> SUCCESS: Executive ReportLab PDF created at: {pdf_path} ({Path(pdf_path).stat().st_size} bytes)")

    # 5. Document Assistant
    print("\n[TEST 5] Testing Document Assistant Extraction & Local Summarizer...")
    from app.documents.doc_service import DocumentService
    readme_path = Path(__file__).resolve().parents[1] / "README.md"
    doc_res = DocumentService.read_document_content(str(readme_path))
    assert doc_res["success"] is True
    assert doc_res["metadata"]["filename"] == "README.md"
    assert doc_res["summary"]["total_words"] > 100
    print(f"-> SUCCESS: README parsed! Total words: {doc_res['summary']['total_words']}, Read time: ~{doc_res['summary']['estimated_read_time_min']} min")

    # 6. Persistent Memory & Backup Snapshot
    print("\n[TEST 6] Testing Memory Storage & Database Snapshot...")
    from app.memory.memory_service import MemoryService
    mem = MemoryService.create_memory(db, key="assistant_role", value="Minecraft Voxel AI Desktop Companion", category="preference")
    assert mem.id is not None
    mems = MemoryService.get_memories(db, search="Minecraft")
    assert len(mems) >= 1
    
    backup_res = MemoryService.create_database_backup()
    assert backup_res["success"] is True
    assert Path(backup_res["filepath"]).exists()
    print(f"-> SUCCESS: Memory stored! Database backup created: {backup_res['filename']} ({backup_res['size_kb']} KB)")

    # 7. Local AI Brain & Tool Calling
    print("\n[TEST 7] Testing Local Companion AI & Intent Tool Execution...")
    import asyncio
    from app.ai.ollama_client import ollama_service
    chat_resp = asyncio.run(ollama_service.chat_generate(
        messages=[{"role": "user", "content": "Hey CHASE, can you open calculator for me?"}],
        model="qwen2.5:3b"
    ))
    assert chat_resp["role"] == "assistant"
    assert len(chat_resp["tool_calls"]) > 0
    fn_name = chat_resp["tool_calls"][0]["function"]["name"]
    assert fn_name == "launch_application"
    print(f"-> SUCCESS: AI responded: '{chat_resp['content']}' with tool '{fn_name}'!")

    db.close()
    print("\n" + "=" * 60)
    print("  ALL 7 TEST SUITES PASSED FLAWLESSLY! (100% OPERATIONAL)")
    print("=" * 60)

if __name__ == "__main__":
    run_all_tests()

