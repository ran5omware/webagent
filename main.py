import time
from pathlib import Path
from playwright.sync_api import sync_playwright
from src.agent import BrowserAgent
from src.config import VIEWPORT_WIDTH, VIEWPORT_HEIGHT, SLOW_MO
from src.console_ui import inject_console, get_task_from_console


def main():
    print("🤖 AI Browser Agent (Persistent Session Mode)")
    print("=" * 60)
    
    user_data_dir = Path.home() / ".webagent" / "session"
    user_data_dir.mkdir(parents=True, exist_ok=True)
    
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(user_data_dir),
            headless=False,
            slow_mo=SLOW_MO,
            viewport={"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        
        page = context.pages[0] if context.pages else context.new_page()
        
        inject_console(page)
        
        agent = BrowserAgent(page, use_console=True)
        
        print("\n📝 Enter task (or 'quit' to exit):")
        
        try:
            while True:
                task = input("\n> ").strip()
                
                if not task:
                    console_task = get_task_from_console(page)
                    if console_task:
                        task = console_task
                        print(f"Task from console: {task}")
                    else:
                        continue
                
                if task.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                print(f"\n{'='*60}\n🎯 {task}\n{'='*60}")
                
                try:
                    agent.run(task)
                except KeyboardInterrupt:
                    print("\n\n⚠️  Task interrupted")
                    continue
                except Exception as e:
                    print(f"\n\n❌ {e}")
                    continue
                
                print("\n" + "="*60)
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
        
        context.close()


if __name__ == "__main__":
    main()
