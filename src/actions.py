import time
import json
from .config import PAGE_CONTENT_LIMIT, MAX_ELEMENTS


def dismiss_overlays(page):
    try:
        overlay_selectors = [
            "button:has-text('Accept')",
            "button:has-text('Agree')",
            "button:has-text('OK')",
            "[data-a-target='consent-banner-accept']",
            "[aria-label='Close']",
            ".cookie-consent button"
        ]
        
        for selector in overlay_selectors:
            try:
                element = page.locator(selector).first
                if element.is_visible(timeout=1000):
                    element.click(timeout=2000)
                    time.sleep(2)
                    return True
            except:
                continue
        return False
    except:
        return False


def search(page, query):
    try:
        print(f"🔍 Search: {query}")
        
        dismiss_overlays(page)
        
        search_selectors = [
            "input[type='search']",
            "input[placeholder*='search' i]",
            "input[placeholder*='поиск' i]",
            "input[aria-label*='search' i]",
            "input[aria-label*='поиск' i]",
            "input[name*='search' i]",
            "input[name='q']",
            "input[data-a-target='tw-input']",
            "input[type='text'][placeholder]"
        ]
        
        for selector in search_selectors:
            try:
                element = page.locator(selector).first
                if element.is_visible(timeout=2000):
                    element.scroll_into_view_if_needed(timeout=2000)
                    element.click(timeout=2000)
                    time.sleep(0.3)
                    
                    element.fill("", timeout=1000)
                    element.fill(query, timeout=5000)
                    time.sleep(0.5)
                    
                    element.press("Enter", timeout=2000)
                    time.sleep(2)
                    
                    return {"ok": True, "query": query}
            except:
                continue
        
        return {"error": "Search input not found"}
    except Exception as e:
        return {"error": str(e)}


def get_page_info(page):
    try:
        dismiss_overlays(page)
        
        content = page.evaluate(f"""
            () => {{
                const blacklist = ['cookie', 'consent', 'privacy', 'advertising'];
                const walker = document.createTreeWalker(
                    document.body,
                    NodeFilter.SHOW_TEXT,
                    {{
                        acceptNode: function(node) {{
                            const text = node.textContent.toLowerCase();
                            if (blacklist.some(word => text.includes(word) && text.length < 200)) {{
                                return NodeFilter.FILTER_REJECT;
                            }}
                            return NodeFilter.FILTER_ACCEPT;
                        }}
                    }}
                );
                
                let text = '';
                let node;
                while (node = walker.nextNode()) {{
                    text += node.textContent + ' ';
                }}
                
                return text.substring(0, {PAGE_CONTENT_LIMIT}).trim();
            }}
        """)
        
        return {
            "url": page.url,
            "title": page.title(),
            "content": content if content else "No content"
        }
    except Exception as e:
        return {"error": str(e)}


def extract_elements(page):
    try:
        dismiss_overlays(page)
        
        elements = page.evaluate(f"""
            () => {{
                const nodes = document.querySelectorAll('a, button, input');
                const blacklist = ['cookie', 'consent', 'privacy', 'advertising', 'policy'];
                const results = [];
                
                for (let el of nodes) {{
                    if (results.length >= {MAX_ELEMENTS}) break;
                    
                    const rect = el.getBoundingClientRect();
                    const inViewport = rect.top >= 0 && 
                                      rect.top < window.innerHeight &&
                                      rect.width > 0 && 
                                      rect.height > 0;
                    
                    if (!inViewport) continue;
                    
                    const text = (el.innerText || el.value || el.placeholder || 
                                 el.getAttribute('aria-label') || '').trim();
                    
                    if (!text || text.length < 2) continue;
                    
                    const textLower = text.toLowerCase();
                    if (blacklist.some(word => textLower.includes(word) && text.length < 40)) {{
                        continue;
                    }}
                    
                    results.push({{
                        idx: results.length,
                        tag: el.tagName.toLowerCase(),
                        text: text.substring(0, 80)
                    }});
                }}
                
                return results;
            }}
        """)
        
        return {"elements": elements[:MAX_ELEMENTS]}
    except Exception as e:
        return {"error": str(e)}


def navigate_to(page, url):
    try:
        print(f"🌐 {url}")
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        time.sleep(2)
        dismiss_overlays(page)
        return {"ok": True}
    except Exception as e:
        return {"error": str(e)}


def click_element(page, description):
    try:
        print(f"🖱️  {description}")
        
        dismiss_overlays(page)
        
        selectors = [
            f"button:has-text('{description}')",
            f"a:has-text('{description}')",
            f"text={description}",
            f"[aria-label*='{description}' i]",
            f"[title*='{description}' i]"
        ]
        
        for selector in selectors:
            try:
                elements = page.locator(selector).all()
                for element in elements[:3]:
                    if element.is_visible(timeout=1000):
                        element.scroll_into_view_if_needed(timeout=2000)
                        time.sleep(0.3)
                        element.click(timeout=5000)
                        time.sleep(1.5)
                        return {"ok": True}
            except:
                continue
        
        return {"error": "not found"}
    except Exception as e:
        return {"error": str(e)}


def type_text(page, text, field_description):
    try:
        print(f"⌨️  {text}")
        
        dismiss_overlays(page)
        
        selectors = [
            f"input[placeholder*='{field_description}' i]",
            f"input[aria-label*='{field_description}' i]",
            "input[type='text']",
            "textarea"
        ]
        
        for selector in selectors:
            try:
                element = page.locator(selector).first
                if element.is_visible(timeout=2000):
                    element.scroll_into_view_if_needed(timeout=2000)
                    element.click(timeout=2000)
                    element.fill(text, timeout=5000)
                    time.sleep(0.5)
                    return {"ok": True}
            except:
                continue
        
        return {"error": "not found"}
    except Exception as e:
        return {"error": str(e)}


def scroll_page(page, direction, amount=500):
    try:
        print(f"📜 {direction}")
        scroll_value = amount if direction == "down" else -amount
        
        before = page.evaluate("window.pageYOffset")
        page.evaluate(f"window.scrollBy(0, {scroll_value})")
        time.sleep(1)
        after = page.evaluate("window.pageYOffset")
        
        return {"ok": True, "scrolled": abs(after - before)}
    except Exception as e:
        return {"error": str(e)}


def press_key(page, key):
    try:
        print(f"⌨️  {key}")
        page.keyboard.press(key)
        time.sleep(1)
        return {"ok": True}
    except Exception as e:
        return {"error": str(e)}


def wait(page, seconds):
    try:
        print(f"⏳ {seconds}s")
        time.sleep(seconds)
        return {"ok": True}
    except Exception as e:
        return {"error": str(e)}


def execute_action(page, function_name, arguments):
    args = json.loads(arguments) if isinstance(arguments, str) else arguments
    
    actions = {
        "navigate_to": lambda: navigate_to(page, args["url"]),
        "search": lambda: search(page, args["query"]),
        "click_element": lambda: click_element(page, args["description"]),
        "type_text": lambda: type_text(page, args["text"], args["field_description"]),
        "get_page_info": lambda: get_page_info(page),
        "scroll_page": lambda: scroll_page(page, args["direction"], args.get("amount", 500)),
        "press_key": lambda: press_key(page, args["key"]),
        "extract_elements": lambda: extract_elements(page),
        "wait": lambda: wait(page, args.get("seconds", 2)),
        "task_complete": lambda: {"done": True, "summary": args["summary"]}
    }
    
    return actions.get(function_name, lambda: {"error": "unknown"})()
