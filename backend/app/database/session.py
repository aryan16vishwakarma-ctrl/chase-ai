"""
SQLAlchemy Session management and DB initializer with default presets and settings.
"""
import json
from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.database.storage import DATABASE_URL, BASE_DATA_DIR
from app.database.models import Base, CompanyProfile, Setting, CharacterPreset

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Create all tables and seed default data if not present."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # 1. Seed CompanyProfile if not exists
        profile = db.query(CompanyProfile).filter_by(id=1).first()
        if not profile:
            profile = CompanyProfile(
                id=1,
                name="CHASE Solutions Inc.",
                address="742 Evergreen Voxel Way, Suite 101, New Delhi / Seattle",
                phone="+1 (555) 234-CHASE",
                email="billing@chaseai.local",
                gstin="22AAAAA0000A1Z5",
                bank_name="Apex Global Bank",
                account_number="98765432109876",
                ifsc_swift="APEX0001234",
                invoice_prefix="INV-",
                default_tax_rate=18.0,
                payment_terms="Payment is appreciated within 15 days of invoice date."
            )
            db.add(profile)

        # 2. Seed Default Settings
        default_settings = {
            "ai_model": "qwen2.5:3b",
            "ai_temperature": 0.7,
            "ai_max_tokens": 1024,
            "ollama_host": "http://127.0.0.1:11434",
            "voice_enabled": True,
            "voice_rate": 1.0,
            "voice_pitch": 1.0,
            "wake_word_enabled": True,
            "wake_word_phrase": "Hey CHASE",
            "push_to_talk_key": "Space",
            "desktop_pet_mode": False,
            "always_on_top": True,
            "character_size": 1.0,
            "startup_with_windows": False,
            "permitted_directories": [
                str(BASE_DATA_DIR),
                str(BASE_DATA_DIR / "documents"),
            ],
            "storage_directory": str(BASE_DATA_DIR)
        }
        for k, v in default_settings.items():
            s = db.query(Setting).filter_by(key=k).first()
            if not s:
                db.add(Setting(key=k, value_json=json.dumps(v)))

        # 3. Seed Default Character Presets
        presets_count = db.query(CharacterPreset).count()
        if presets_count == 0:
            default_presets = [
                {
                    "name": "Classic CHASE",
                    "is_active": True,
                    "config": {
                        "body": {
                            "height": 1.0,
                            "headSize": 1.0,
                            "bodyWidth": 1.0,
                            "armLength": 1.0,
                            "legLength": 1.0,
                            "skinTone": "#ffcd94",
                            "bodyTexture": "smooth"
                        },
                        "face": {
                            "eyeShape": "standard",
                            "eyeSize": 1.0,
                            "eyeColor": "#06b6d4",
                            "eyeGlow": True,
                            "eyeSpacing": 1.0,
                            "eyebrows": "neutral",
                            "mouthShape": "smile",
                            "expression": "happy"
                        },
                        "hair": {
                            "style": "bangs",
                            "color": "#3d2314",
                            "length": 1.0,
                            "accessory": "none"
                        },
                        "clothing": {
                            "outfit": "hoodie",
                            "primaryColor": "#0891b2",
                            "secondaryColor": "#1e293b",
                            "armor": "none"
                        },
                        "accessories": {
                            "glasses": "none",
                            "headwear": "none",
                            "headphones": True,
                            "headphonesColor": "#06b6d4",
                            "backpack": False,
                            "watch": True,
                            "scarf": False
                        },
                        "effects": {
                            "aura": "cyan",
                            "particles": "sparkles",
                            "outlineColor": "#22d3ee",
                            "glowIntensity": 0.8
                        }
                    }
                },
                {
                    "name": "Cyberpunk Operator",
                    "is_active": False,
                    "config": {
                        "body": {
                            "height": 1.05,
                            "headSize": 0.95,
                            "bodyWidth": 1.0,
                            "armLength": 1.0,
                            "legLength": 1.05,
                            "skinTone": "#f5d0b5",
                            "bodyTexture": "smooth"
                        },
                        "face": {
                            "eyeShape": "visor",
                            "eyeSize": 1.2,
                            "eyeColor": "#a855f7",
                            "eyeGlow": True,
                            "eyeSpacing": 1.0,
                            "eyebrows": "sharp",
                            "mouthShape": "serious",
                            "expression": "neutral"
                        },
                        "hair": {
                            "style": "mohawk",
                            "color": "#ec4899",
                            "length": 1.1,
                            "accessory": "cyber_clip"
                        },
                        "clothing": {
                            "outfit": "jacket",
                            "primaryColor": "#18181b",
                            "secondaryColor": "#a855f7",
                            "armor": "none"
                        },
                        "accessories": {
                            "glasses": "cyber_visor",
                            "headwear": "none",
                            "headphones": True,
                            "headphonesColor": "#ec4899",
                            "backpack": False,
                            "watch": True,
                            "scarf": False
                        },
                        "effects": {
                            "aura": "purple",
                            "particles": "lightning",
                            "outlineColor": "#a855f7",
                            "glowIntensity": 1.2
                        }
                    }
                },
                {
                    "name": "Diamond Miner",
                    "is_active": False,
                    "config": {
                        "body": {
                            "height": 0.98,
                            "headSize": 1.05,
                            "bodyWidth": 1.1,
                            "armLength": 1.0,
                            "legLength": 0.95,
                            "skinTone": "#e0ac69",
                            "bodyTexture": "rugged"
                        },
                        "face": {
                            "eyeShape": "standard",
                            "eyeSize": 1.0,
                            "eyeColor": "#38bdf8",
                            "eyeGlow": False,
                            "eyeSpacing": 1.0,
                            "eyebrows": "determined",
                            "mouthShape": "grin",
                            "expression": "happy"
                        },
                        "hair": {
                            "style": "steve",
                            "color": "#451a03",
                            "length": 1.0,
                            "accessory": "miner_lamp"
                        },
                        "clothing": {
                            "outfit": "armor",
                            "primaryColor": "#0284c7",
                            "secondaryColor": "#38bdf8",
                            "armor": "diamond"
                        },
                        "accessories": {
                            "glasses": "safety_goggles",
                            "headwear": "helmet",
                            "headphones": False,
                            "headphonesColor": "#000000",
                            "backpack": True,
                            "watch": False,
                            "scarf": False
                        },
                        "effects": {
                            "aura": "cyan",
                            "particles": "gem_sparkle",
                            "outlineColor": "#38bdf8",
                            "glowIntensity": 0.6
                        }
                    }
                },
                {
                    "name": "Formal Executive",
                    "is_active": False,
                    "config": {
                        "body": {
                            "height": 1.02,
                            "headSize": 1.0,
                            "bodyWidth": 0.98,
                            "armLength": 1.0,
                            "legLength": 1.0,
                            "skinTone": "#ffdbac",
                            "bodyTexture": "smooth"
                        },
                        "face": {
                            "eyeShape": "classic",
                            "eyeSize": 0.9,
                            "eyeColor": "#10b981",
                            "eyeGlow": False,
                            "eyeSpacing": 1.0,
                            "eyebrows": "refined",
                            "mouthShape": "smile",
                            "expression": "neutral"
                        },
                        "hair": {
                            "style": "side_part",
                            "color": "#1c1917",
                            "length": 0.9,
                            "accessory": "none"
                        },
                        "clothing": {
                            "outfit": "formal",
                            "primaryColor": "#0f172a",
                            "secondaryColor": "#e2e8f0",
                            "armor": "none"
                        },
                        "accessories": {
                            "glasses": "wireframe",
                            "headwear": "none",
                            "headphones": False,
                            "headphonesColor": "#000000",
                            "backpack": False,
                            "watch": True,
                            "scarf": False
                        },
                        "effects": {
                            "aura": "emerald",
                            "particles": "subtle_stars",
                            "outlineColor": "#10b981",
                            "glowIntensity": 0.4
                        }
                    }
                },
                {
                    "name": "Wizard Scholar",
                    "is_active": False,
                    "config": {
                        "body": {
                            "height": 1.0,
                            "headSize": 1.0,
                            "bodyWidth": 0.95,
                            "armLength": 1.0,
                            "legLength": 1.0,
                            "skinTone": "#f7d5b8",
                            "bodyTexture": "smooth"
                        },
                        "face": {
                            "eyeShape": "mystic",
                            "eyeSize": 1.0,
                            "eyeColor": "#8b5cf6",
                            "eyeGlow": True,
                            "eyeSpacing": 1.0,
                            "eyebrows": "arched",
                            "mouthShape": "smile",
                            "expression": "thinking"
                        },
                        "hair": {
                            "style": "long_flow",
                            "color": "#6366f1",
                            "length": 1.3,
                            "accessory": "none"
                        },
                        "clothing": {
                            "outfit": "robe",
                            "primaryColor": "#4c1d95",
                            "secondaryColor": "#c084fc",
                            "armor": "none"
                        },
                        "accessories": {
                            "glasses": "monocle",
                            "headwear": "wizard_hat",
                            "headphones": False,
                            "headphonesColor": "#000000",
                            "backpack": True,
                            "watch": False,
                            "scarf": True
                        },
                        "effects": {
                            "aura": "purple",
                            "particles": "magic_runes",
                            "outlineColor": "#8b5cf6",
                            "glowIntensity": 1.0
                        }
                    }
                },
                {
                    "name": "Cozy Winter Voxel",
                    "is_active": False,
                    "config": {
                        "body": {
                            "height": 0.95,
                            "headSize": 1.08,
                            "bodyWidth": 1.05,
                            "armLength": 0.98,
                            "legLength": 0.95,
                            "skinTone": "#ffe0bd",
                            "bodyTexture": "smooth"
                        },
                        "face": {
                            "eyeShape": "cute",
                            "eyeSize": 1.1,
                            "eyeColor": "#059669",
                            "eyeGlow": False,
                            "eyeSpacing": 1.05,
                            "eyebrows": "soft",
                            "mouthShape": "cat_smile",
                            "expression": "happy"
                        },
                        "hair": {
                            "style": "beanie_hair",
                            "color": "#b45309",
                            "length": 1.0,
                            "accessory": "none"
                        },
                        "clothing": {
                            "outfit": "sweater",
                            "primaryColor": "#047857",
                            "secondaryColor": "#f8fafc",
                            "armor": "none"
                        },
                        "accessories": {
                            "glasses": "round",
                            "headwear": "beanie",
                            "headphones": False,
                            "headphonesColor": "#000000",
                            "backpack": False,
                            "watch": False,
                            "scarf": True
                        },
                        "effects": {
                            "aura": "none",
                            "particles": "snow_sparkles",
                            "outlineColor": "#34d399",
                            "glowIntensity": 0.3
                        }
                    }
                }
            ]
            for p in default_presets:
                db.add(CharacterPreset(
                    name=p["name"],
                    config_json=json.dumps(p["config"]),
                    is_active=p["is_active"]
                ))

        # 4. Seed Anime Goku-Inspired Presets
        anime_presets = [
            {
                "name": "Classic Martial Warrior",
                "is_active": True,
                "config": {
                    "transformation": "base",
                    "body": {
                        "height": 1.0, "headSize": 0.95, "bodyWidth": 1.05,
                        "armLength": 1.0, "legLength": 1.0, "skinTone": "#ffcd94",
                        "bodyTexture": "athletic", "muscleDefinition": 1.2,
                        "shoulderWidth": 1.15, "armSize": 1.15, "legSize": 1.1
                    },
                    "face": {
                        "eyeShape": "anime_classic", "eyeSize": 1.0, "eyeColor": "#1e293b",
                        "eyeGlow": False, "eyeSpacing": 1.0, "eyebrows": "sharp",
                        "mouthShape": "confident", "expression": "confident"
                    },
                    "hair": {
                        "style": "classic_spiky", "color": "#171717", "length": 1.2,
                        "accessory": "none", "glow": False, "metallic": False, "auraIntensity": 0.5
                    },
                    "clothing": {
                        "outfit": "orange_gi", "primaryColor": "#ea580c", "secondaryColor": "#1e3a8a",
                        "wristbandColor": "#1e3a8a", "sashColor": "#1e3a8a", "bootColor": "#1e3a8a",
                        "armor": "none", "material": "cloth"
                    },
                    "accessories": {
                        "glasses": "none", "headwear": "none", "headphones": False,
                        "headphonesColor": "#06b6d4", "backpack": False, "watch": False, "scarf": False
                    },
                    "effects": {
                        "aura": "none", "auraColor": "#facc15", "particles": "none",
                        "outlineColor": "#000000", "glowIntensity": 0.0,
                        "lightning": False, "energyRings": False, "groundShockwaves": False
                    }
                }
            },
            {
                "name": "Ascended Golden Form",
                "is_active": False,
                "config": {
                    "transformation": "golden",
                    "body": {
                        "height": 1.05, "headSize": 0.95, "bodyWidth": 1.1,
                        "armLength": 1.0, "legLength": 1.0, "skinTone": "#ffcd94",
                        "bodyTexture": "athletic", "muscleDefinition": 1.35,
                        "shoulderWidth": 1.2, "armSize": 1.25, "legSize": 1.15
                    },
                    "face": {
                        "eyeShape": "anime_fierce", "eyeSize": 1.05, "eyeColor": "#10b981",
                        "eyeGlow": True, "eyeSpacing": 1.0, "eyebrows": "fierce",
                        "mouthShape": "smirk", "expression": "fierce"
                    },
                    "hair": {
                        "style": "upright_spikes", "color": "#facc15", "length": 1.35,
                        "accessory": "none", "glow": True, "metallic": True, "auraIntensity": 1.2
                    },
                    "clothing": {
                        "outfit": "orange_gi", "primaryColor": "#ea580c", "secondaryColor": "#1e3a8a",
                        "wristbandColor": "#1e3a8a", "sashColor": "#1e3a8a", "bootColor": "#1e3a8a",
                        "armor": "none", "material": "cloth"
                    },
                    "accessories": {
                        "glasses": "none", "headwear": "none", "headphones": False,
                        "headphonesColor": "#06b6d4", "backpack": False, "watch": False, "scarf": False
                    },
                    "effects": {
                        "aura": "golden", "auraColor": "#eab308", "particles": "lightning",
                        "outlineColor": "#fde047", "glowIntensity": 1.3,
                        "lightning": True, "energyRings": True, "groundShockwaves": True
                    }
                }
            },
            {
                "name": "Divine Blue Energy",
                "is_active": False,
                "config": {
                    "transformation": "blue",
                    "body": {
                        "height": 1.02, "headSize": 0.95, "bodyWidth": 1.08,
                        "armLength": 1.0, "legLength": 1.0, "skinTone": "#ffcd94",
                        "bodyTexture": "athletic", "muscleDefinition": 1.25,
                        "shoulderWidth": 1.18, "armSize": 1.2, "legSize": 1.12
                    },
                    "face": {
                        "eyeShape": "anime_focused", "eyeSize": 1.0, "eyeColor": "#38bdf8",
                        "eyeGlow": True, "eyeSpacing": 1.0, "eyebrows": "determined",
                        "mouthShape": "serious", "expression": "focused"
                    },
                    "hair": {
                        "style": "upright_spikes", "color": "#06b6d4", "length": 1.35,
                        "accessory": "none", "glow": True, "metallic": True, "auraIntensity": 1.5
                    },
                    "clothing": {
                        "outfit": "orange_gi", "primaryColor": "#ea580c", "secondaryColor": "#1e3a8a",
                        "wristbandColor": "#1e3a8a", "sashColor": "#1e3a8a", "bootColor": "#1e3a8a",
                        "armor": "none", "material": "cloth"
                    },
                    "accessories": {
                        "glasses": "none", "headwear": "none", "headphones": False,
                        "headphonesColor": "#06b6d4", "backpack": False, "watch": False, "scarf": False
                    },
                    "effects": {
                        "aura": "blue", "auraColor": "#06b6d4", "particles": "ki_orbs",
                        "outlineColor": "#67e8f9", "glowIntensity": 1.5,
                        "lightning": True, "energyRings": True, "groundShockwaves": True
                    }
                }
            },
            {
                "name": "Crimson Kaioken Striker",
                "is_active": False,
                "config": {
                    "transformation": "crimson",
                    "body": {
                        "height": 1.0, "headSize": 0.95, "bodyWidth": 1.06,
                        "armLength": 1.0, "legLength": 1.0, "skinTone": "#ffcd94",
                        "bodyTexture": "athletic", "muscleDefinition": 1.3,
                        "shoulderWidth": 1.16, "armSize": 1.2, "legSize": 1.12
                    },
                    "face": {
                        "eyeShape": "anime_classic", "eyeSize": 1.05, "eyeColor": "#dc2626",
                        "eyeGlow": True, "eyeSpacing": 1.0, "eyebrows": "sharp",
                        "mouthShape": "confident", "expression": "confident"
                    },
                    "hair": {
                        "style": "wild_messy", "color": "#ef4444", "length": 1.25,
                        "accessory": "none", "glow": True, "metallic": False, "auraIntensity": 1.4
                    },
                    "clothing": {
                        "outfit": "red_gi", "primaryColor": "#dc2626", "secondaryColor": "#171717",
                        "wristbandColor": "#171717", "sashColor": "#171717", "bootColor": "#171717",
                        "armor": "none", "material": "cloth"
                    },
                    "accessories": {
                        "glasses": "none", "headwear": "none", "headphones": False,
                        "headphonesColor": "#06b6d4", "backpack": False, "watch": False, "scarf": False
                    },
                    "effects": {
                        "aura": "crimson", "auraColor": "#f43f5e", "particles": "flame_sparks",
                        "outlineColor": "#fda4af", "glowIntensity": 1.4,
                        "lightning": False, "energyRings": True, "groundShockwaves": True
                    }
                }
            },
            {
                "name": "Silver Instinct Master",
                "is_active": False,
                "config": {
                    "transformation": "silver",
                    "body": {
                        "height": 1.04, "headSize": 0.95, "bodyWidth": 1.08,
                        "armLength": 1.0, "legLength": 1.0, "skinTone": "#ffcd94",
                        "bodyTexture": "athletic", "muscleDefinition": 1.3,
                        "shoulderWidth": 1.18, "armSize": 1.22, "legSize": 1.12
                    },
                    "face": {
                        "eyeShape": "anime_focused", "eyeSize": 1.0, "eyeColor": "#94a3b8",
                        "eyeGlow": True, "eyeSpacing": 1.0, "eyebrows": "sharp",
                        "mouthShape": "neutral", "expression": "calm"
                    },
                    "hair": {
                        "style": "wild_messy", "color": "#e2e8f0", "length": 1.4,
                        "accessory": "none", "glow": True, "metallic": True, "auraIntensity": 1.8
                    },
                    "clothing": {
                        "outfit": "blue_gi", "primaryColor": "#1e3a8a", "secondaryColor": "#ffffff",
                        "wristbandColor": "#1e3a8a", "sashColor": "#ffffff", "bootColor": "#1e3a8a",
                        "armor": "none", "material": "cloth"
                    },
                    "accessories": {
                        "glasses": "none", "headwear": "none", "headphones": False,
                        "headphonesColor": "#06b6d4", "backpack": False, "watch": False, "scarf": False
                    },
                    "effects": {
                        "aura": "silver", "auraColor": "#cbd5e1", "particles": "cosmic_stardust",
                        "outlineColor": "#ffffff", "glowIntensity": 1.8,
                        "lightning": True, "energyRings": True, "groundShockwaves": True
                    }
                }
            }
        ]
        for ap in anime_presets:
            existing = db.query(CharacterPreset).filter_by(name=ap["name"]).first()
            if not existing:
                db.add(CharacterPreset(
                    name=ap["name"],
                    config_json=json.dumps(ap["config"]),
                    is_active=ap["is_active"]
                ))

        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()

