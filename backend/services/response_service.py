"""
Response Generation Service.
Returns category-specific suggested response templates.
"""

RESPONSE_TEMPLATES = {
    "Network": """Thank you for reporting this network issue. Here are some quick troubleshooting steps:

1. Disconnect and reconnect to the network or VPN client
2. Restart your router/modem if you're on a home network
3. Check whether other devices on the same network are affected
4. Clear your browser cache and try in an incognito/private window
5. Try a wired Ethernet connection if you're currently on WiFi

If the issue persists, please share:
- Your IP address (visit whatismyip.com)
- A screenshot of any error messages
- The exact time the issue started
- Whether it affects all sites or just internal ones

Our network team will investigate further and follow up shortly.""",

    "Software": """Thank you for reporting this software issue. Please try the following:

1. Restart the application and attempt the action again
2. Check whether any updates are available and apply them
3. Clear the application cache or reset its settings
4. Temporarily disable browser extensions or antivirus software
5. Reproduce the issue on a different device to isolate it

To help us resolve this faster, please provide:
- The exact error message or error code
- Step-by-step instructions to reproduce the issue
- The software version and your operating system
- Screenshots or screen recording of the problem

Our support team will investigate and respond with a solution.""",

    "Hardware": """Thank you for reporting this hardware issue. Before escalating, try these steps:

1. Check that all cables and connections are firmly seated
2. Restart the device completely (full power-off, not sleep/hibernate)
3. Check Device Manager for driver warnings or outdated drivers
4. Test the device on a different computer or port if applicable
5. Run the built-in hardware diagnostics tool for your device

Please gather the following to help us assist you:
- Device make, model, and serial number
- When the issue first started
- Any recent changes to your setup (new cables, updates, moves)
- Photos or video of the issue if it is visually apparent

Our hardware team will review and arrange a replacement or repair if needed.""",

    "Access": """Thank you for your access request. Here is how we can help:

**Password reset:**
1. Use the "Forgot Password" link on the login page
2. Check your inbox (and spam folder) for the reset email
3. Follow the reset link within 15 minutes before it expires

**Permission requests:**
1. Specify the exact resource, system, or folder you need access to
2. Include your employee ID or work email
3. State the access level required (read / write / admin)
4. Provide a brief business justification

**Account lockouts:**
- After too many failed attempts, accounts lock for 30 minutes automatically
- Contact IT directly for immediate unlock if you need urgent access

Your request will be processed within 4 business hours during working days.""",

    "Billing": """Thank you for contacting us about a billing matter. We're happy to help.

**For invoice queries:**
- Please provide the invoice number and the charge date
- Specify which line item you're questioning

**For refund requests:**
- Provide the transaction ID and original payment method
- Describe the reason for the refund (duplicate charge, cancellation, etc.)
- Refunds are typically processed within 5–10 business days

**For payment failures:**
- Verify your card details and billing address are up to date
- Ensure your card has not expired or been blocked by your bank
- Try an alternative payment method if the issue persists

**For subscription changes:**
- Log into your account and navigate to Settings → Billing
- Changes take effect at the next billing cycle

Our billing team will respond to your query within 24 business hours.""",
}


def generate_response(category: str) -> str:
    """Return the suggested response template for a given category."""
    return RESPONSE_TEMPLATES.get(category, RESPONSE_TEMPLATES["Software"])
