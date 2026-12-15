// CHASE Tauri 2 Desktop Application Entry & Commands
use tauri::{AppHandle, Manager, Window};

#[tauri::command]
fn toggle_pet_mode(window: Window, enable: bool) -> Result<(), String> {
    if enable {
        // Compact floating pet dimensions
        let _ = window.set_size(tauri::Size::Logical(tauri::LogicalSize {
            width: 380.0,
            height: 520.0,
        }));
        let _ = window.set_always_on_top(true);
    } else {
        // Full workspace dimensions
        let _ = window.set_size(tauri::Size::Logical(tauri::LogicalSize {
            width: 1280.0,
            height: 820.0,
        }));
        let _ = window.set_always_on_top(false);
    }
    Ok(())
}

#[tauri::command]
fn set_always_on_top(window: Window, on_top: bool) -> Result<(), String> {
    window.set_always_on_top(on_top).map_err(|e| e.to_string())
}

#[tauri::command]
fn get_app_version() -> &'static str {
    "1.0.0"
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_fs::init())
        .invoke_handler(tauri::generate_handler![
            toggle_pet_mode,
            set_always_on_top,
            get_app_version
        ])
        .run(tauri::generate_context!())
        .expect("error while running CHASE desktop application");
}

