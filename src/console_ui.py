CONSOLE_HTML = """
<div id="ai-console" style="
    position: fixed;
    bottom: 20px;
    right: 20px;
    width: 450px;
    max-height: 600px;
    background: rgba(17, 25, 40, 0.95);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(99, 179, 237, 0.3);
    border-radius: 12px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
    z-index: 999999;
    font-family: 'Segoe UI', system-ui, sans-serif;
    display: flex;
    flex-direction: column;
">
    <div style="
        padding: 12px 16px;
        background: linear-gradient(135deg, rgba(99, 179, 237, 0.2), rgba(155, 135, 245, 0.2));
        border-bottom: 1px solid rgba(99, 179, 237, 0.3);
        border-radius: 12px 12px 0 0;
        display: flex;
        align-items: center;
        justify-content: space-between;
    ">
        <div style="display: flex; align-items: center; gap: 8px;">
            <div style="
                width: 8px;
                height: 8px;
                border-radius: 50%;
                background: #10b981;
                box-shadow: 0 0 8px #10b981;
                animation: pulse 2s infinite;
            "></div>
            <span style="color: #e0e7ff; font-weight: 600; font-size: 14px;">AI Agent</span>
        </div>
        <div style="color: #94a3b8; font-size: 11px;">gpt-4o-mini</div>
    </div>
    
    <div id="console-messages" style="
        flex: 1;
        overflow-y: auto;
        padding: 12px;
        min-height: 200px;
        max-height: 400px;
    "></div>
    
    <div style="
        padding: 12px;
        border-top: 1px solid rgba(99, 179, 237, 0.2);
    ">
        <input id="console-input" type="text" placeholder="Enter task..." style="
            width: 100%;
            padding: 10px 12px;
            background: rgba(30, 41, 59, 0.8);
            border: 1px solid rgba(99, 179, 237, 0.3);
            border-radius: 8px;
            color: #e0e7ff;
            font-size: 13px;
            outline: none;
            transition: all 0.2s;
        " />
    </div>
    
    <style>
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        #console-messages::-webkit-scrollbar {
            width: 6px;
        }
        
        #console-messages::-webkit-scrollbar-track {
            background: rgba(30, 41, 59, 0.3);
            border-radius: 3px;
        }
        
        #console-messages::-webkit-scrollbar-thumb {
            background: rgba(99, 179, 237, 0.3);
            border-radius: 3px;
        }
        
        #console-input:focus {
            border-color: rgba(99, 179, 237, 0.6);
            box-shadow: 0 0 0 3px rgba(99, 179, 237, 0.1);
        }
    </style>
</div>

<script>
    const messages = document.getElementById('console-messages');
    const input = document.getElementById('console-input');
    
    function addMessage(text, type = 'agent') {
        const msg = document.createElement('div');
        msg.style.cssText = `
            margin-bottom: 10px;
            padding: 10px 12px;
            border-radius: 8px;
            font-size: 13px;
            line-height: 1.5;
            ${type === 'user' 
                ? 'background: rgba(99, 179, 237, 0.15); color: #bfdbfe; border-left: 3px solid #3b82f6;'
                : type === 'tool'
                ? 'background: rgba(245, 158, 11, 0.1); color: #fcd34d; border-left: 3px solid #f59e0b; font-family: monospace; font-size: 12px;'
                : type === 'error'
                ? 'background: rgba(239, 68, 68, 0.1); color: #fca5a5; border-left: 3px solid #ef4444;'
                : 'background: rgba(155, 135, 245, 0.1); color: #ddd6fe; border-left: 3px solid #8b5cf6;'
            }
        `;
        msg.textContent = text;
        messages.appendChild(msg);
        messages.scrollTop = messages.scrollHeight;
    }
    
    input.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && input.value.trim()) {
            addMessage(input.value, 'user');
            window.aiAgentTask = input.value;
            input.value = '';
        }
    });
    
    window.addAgentMessage = addMessage;
</script>
"""


def inject_console(page):
    try:
        page.evaluate(f"document.body.insertAdjacentHTML('beforeend', `{CONSOLE_HTML}`)")
    except:
        pass


def add_message(page, text, msg_type='agent'):
    try:
        page.evaluate(f"window.addAgentMessage(`{text}`, '{msg_type}')")
    except:
        pass


def get_task_from_console(page):
    try:
        task = page.evaluate("window.aiAgentTask")
        page.evaluate("window.aiAgentTask = null")
        return task
    except:
        return None
