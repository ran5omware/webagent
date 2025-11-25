DANGEROUS_ACTIONS = {
    "navigate_to": ["checkout", "payment", "pay", "delete", "remove", "logout"],
    "click_element": ["delete", "remove", "buy", "purchase", "checkout", "pay", "logout", "sign out"],
    "type_text": []
}


def is_dangerous_action(function_name, arguments):
    if function_name not in DANGEROUS_ACTIONS:
        return False
    
    keywords = DANGEROUS_ACTIONS[function_name]
    args_str = str(arguments).lower()
    
    return any(keyword in args_str for keyword in keywords)


def get_confirmation_message(function_name, arguments):
    return f"⚠️  Potentially dangerous action: {function_name}\nArgs: {arguments}\n\nContinue? (y/n): "
