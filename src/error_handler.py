import time


class ErrorHandler:
    def __init__(self, max_retries=3):
        self.max_retries = max_retries
        self.retry_count = {}
    
    def should_retry(self, action_name):
        count = self.retry_count.get(action_name, 0)
        return count < self.max_retries
    
    def record_retry(self, action_name):
        self.retry_count[action_name] = self.retry_count.get(action_name, 0) + 1
    
    def reset(self, action_name):
        self.retry_count.pop(action_name, None)
    
    def handle_error(self, page, function_name, arguments, error):
        if not self.should_retry(function_name):
            return {"error": f"Max retries exceeded: {error}"}
        
        self.record_retry(function_name)
        
        print(f"\n⚠️  Error in {function_name}: {error}")
        print(f"   Retry {self.retry_count[function_name]}/{self.max_retries}")
        
        time.sleep(1)
        
        if function_name == "click_element":
            return self._retry_click_with_scroll(page, arguments)
        elif function_name == "type_text":
            return self._retry_type_with_focus(page, arguments)
        
        return {"error": str(error)}
    
    def _retry_click_with_scroll(self, page, arguments):
        try:
            page.evaluate("window.scrollBy(0, 200)")
            time.sleep(0.5)
            return {"ok": True, "retried": True}
        except Exception as e:
            return {"error": str(e)}
    
    def _retry_type_with_focus(self, page, arguments):
        try:
            page.keyboard.press("Tab")
            time.sleep(0.5)
            return {"ok": True, "retried": True}
        except Exception as e:
            return {"error": str(e)}
