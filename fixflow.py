import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import time
import re
import json
from streamlit_lottie import st_lottie
import base64

st.set_page_config(
    page_title="FixFlow User Dashboard",
    page_icon="🧩",
    layout="wide"
)

# Data Models
CATEGORY_MAP = {
    'Product-Related Issues': ['Defective Product', 'Product Quality', 'Wrong Product','Late Delivery','Package Condition','Shipping Errors'],
    'Payment & Pricing': ['Billing Issue', 'Pricing Problems', 'Refund Delays', 'Internet/Telecom', 'Waste Management'],
    'Return & Refunds': ['Return Process', 'Refund Issues', 'Exchange Problems'],
    'Website Issues': ['Technical Glitches', 'UI/UX Problems', 'Account Security'],
    'Seller & Third-Party Issues': ['Seller Misconduct', 'Marketplace Problem', 'Third-Party Services'],
    'Promotion & Offers': ['Coupon & Discount Issues', 'Reward Points', 'Flash Sale Problem'],
    'Customer Services': ['Support Quality', 'Escalation Issues', 'Communication Gaps']
}

# Auto-Resolution Knowledge Base
AUTO_RESOLUTION_KB = {
    # Payment & Billing Issues
    'payment_failed': {
        'keywords': ['payment failed', 'transaction failed', 'payment not working', 'card declined', 'payment error'],
        'solution': """💳 **Payment Failed - Quick Resolution**

**Common Solutions:**
1. **Check Card Details**: Verify card number, expiry date, and CVV
2. **Insufficient Balance**: Ensure your account has sufficient funds
3. **Bank Restrictions**: Contact your bank for international/online transaction limits
4. **Try Different Payment Method**: Use UPI, net banking, or different card
5. **Clear Browser Cache**: Clear cookies and try again

**Still Having Issues?**
- Wait 30 minutes and retry
- Use incognito/private browsing mode
- Contact your bank for transaction limits

If these steps don't work, I can file a complaint for manual review.""",
        'actions': ['Try again', 'File complaint', 'Contact bank support']
    },
    
    'refund_status': {
        'keywords': ['refund status', 'where is my refund', 'refund not received', 'refund processing'],
        'solution': """💰 **Refund Status Information**

**Typical Refund Timeline:**
- **Credit/Debit Cards**: 5-7 business days
- **Net Banking**: 3-5 business days  
- **UPI/Wallet**: 1-3 business days
- **Cash on Delivery**: 7-10 business days

**Check Your Refund:**
1. Check your bank statement/app
2. Look for transaction from our merchant name
3. Contact your bank if amount not visible

**Refund Processing Stages:**
✅ Refund Initiated → 🔄 Processing → 💳 Credited to Account

If it's been longer than expected timeline, I can escalate this for you.""",
        'actions': ['Check bank statement', 'File complaint', 'Call bank']
    },

    # Website/Technical Issues
    'website_slow': {
        'keywords': ['website slow', 'page not loading', 'site not working', 'loading problem', 'website down'],
        'solution': """🌐 **Website Performance Issues - Quick Fix**

**Immediate Solutions:**
1. **Refresh Page**: Press Ctrl+F5 (Windows) or Cmd+R (Mac)
2. **Check Internet**: Test other websites to verify connection
3. **Clear Browser Cache**: 
   - Chrome: Settings → Privacy → Clear browsing data
   - Firefox: Settings → Privacy → Clear Data
4. **Try Different Browser**: Chrome, Firefox, Safari, Edge
5. **Disable Extensions**: Turn off ad-blockers temporarily
6. **Use Incognito Mode**: Private browsing without cache

**Mobile Users:**
- Close and reopen the app
- Check app updates in store
- Restart your device

Most loading issues resolve with these steps. Try them in order!""",
        'actions': ['Refresh page', 'Clear cache', 'File complaint']
    },

    'login_issues': {
        'keywords': ['cant login', 'login problem', 'password wrong', 'account locked', 'forgot password'],
        'solution': """🔐 **Login Issues - Step by Step Solution**

**Password Problems:**
1. **Reset Password**: Click "Forgot Password" on login page
2. **Check Email**: Look in spam/junk folder for reset link
3. **Use Correct Email**: Ensure you're using registered email ID
4. **Case Sensitive**: Check caps lock and spelling

**Account Locked:**
- Wait 30 minutes and try again
- Too many failed attempts temporarily lock accounts
- Use password reset if you remember email

**Still Can't Access?**
- Try different browser or device
- Clear browser cookies
- Check if caps lock is on

Need immediate access? I can help you file a priority request.""",
        'actions': ['Reset password', 'Try again', 'File complaint']
    },

    # Order & Delivery Issues
    'order_delayed': {
        'keywords': ['order delayed', 'late delivery', 'where is my order', 'delivery late', 'order not received'],
        'solution': """📦 **Order Delivery Information**

**Check Your Order Status:**
1. Go to "My Orders" section
2. Look for tracking ID/number
3. Click tracking link for real-time updates

**Delivery Delays Can Happen Due To:**
- Weather conditions
- High order volume
- Address verification issues
- Local transport disruptions
- Festival/holiday seasons

**Expected Delivery Times:**
- **Same City**: 1-2 days
- **Metro Cities**: 2-4 days
- **Other Cities**: 4-7 days
- **Remote Areas**: 7-10 days

**If Order is Significantly Delayed:**
I can check with logistics team and provide priority resolution.""",
        'actions': ['Track order', 'Contact delivery partner', 'File complaint']
    },

    'wrong_item': {
        'keywords': ['wrong item', 'different product', 'incorrect item', 'wrong size', 'wrong color'],
        'solution': """📦 **Wrong Item Received - Return Process**

**Immediate Steps:**
1. **Don't Panic**: We'll resolve this quickly
2. **Keep Original Packaging**: Don't discard box/packaging
3. **Take Photos**: Capture item and packaging for reference

**Return Process:**
1. Go to "My Orders" → Find your order
2. Click "Return/Exchange" 
3. Select "Wrong Item Received"
4. Upload photos of received item
5. Schedule pickup (usually next day)

**What Happens Next:**
- Pickup scheduled within 24 hours
- Correct item shipped immediately
- Refund processed if needed
- No extra charges for our mistake

This is our mistake and we'll fix it fast! Need urgent replacement?""",
        'actions': ['Start return', 'Schedule pickup', 'File complaint']
    },

    # General Service Issues
    'complaint_process': {
        'keywords': ['how to complain', 'complaint process', 'how to file complaint', 'report issue'],
        'solution': """📝 **How to File a Complaint**

**Quick Filing Options:**
1. **AI Assistant**: Tell me your issue (fastest)
2. **Dashboard**: Go to complaint form
3. **Phone**: Call customer service
4. **Email**: Send details to support team

**Information Needed:**
- Order ID (if applicable)
- Issue description
- Your contact details
- Priority level
- Supporting photos/documents

**What Happens After Filing:**
1. **Instant**: Complaint ID generated
2. **24 hours**: Initial review
3. **48-72 hours**: Resolution/update
4. **Follow-up**: SMS/Email updates

**Priority Levels:**
- 🔴 Critical: 4-6 hours
- 🟡 High: 24 hours
- 🟢 Medium: 48-72 hours
- ⚪ Low: 3-5 days

Ready to file a complaint now?""",
        'actions': ['File complaint now', 'Call support', 'Email support']
    },

    # Account Issues
    'profile_update': {
        'keywords': ['update profile', 'change address', 'update phone', 'change email', 'account details'],
        'solution': """👤 **Update Account Information**

**How to Update Profile:**
1. Go to **Account Settings** or **Profile**
2. Click **Edit** next to the field you want to change
3. Make your changes
4. Click **Save** or **Update**

**What You Can Update:**
- ✅ Name, Phone number
- ✅ Email address (needs verification)
- ✅ Addresses (add/edit/delete)
- ✅ Communication preferences
- ⚠️ Some changes may need verification

**Important Notes:**
- Email changes require OTP verification
- Primary address affects delivery calculations
- Keep contact info updated for order updates

**Verification Issues:**
If OTP not received, check spam folder or try after 5 minutes.

Need help with specific profile changes?""",
        'actions': ['Go to profile', 'Update address', 'File complaint']
    }
}

# Initialize session state
if 'complaints' not in st.session_state:
    st.session_state.complaints = []

if 'chat_messages' not in st.session_state:
    st.session_state.chat_messages = [
        {
            'type': 'bot',
            'content': "👋 Hello! I'm FixFlow AI Assistant. I can help you with:\n\n• **Instant Solutions** for common issues\n• Filing new complaints when needed\n• Tracking complaint status\n• General municipal services information\n\n💡 **Try me first!** I can solve many issues instantly without filing a complaint. What's troubling you today?",
            'timestamp': datetime.now(),
            'actions': ['Payment issue', 'Website problem', 'Order delay', 'Login trouble']
        }
    ]

if 'show_chatbot' not in st.session_state:
    st.session_state.show_chatbot = False

if 'show_complaint_form' not in st.session_state:
    st.session_state.show_complaint_form = False

if 'conversation_context' not in st.session_state:
    st.session_state.conversation_context = {'attempted_solutions': [], 'current_issue': None}

def generate_complaint_id():
    """Generate a unique complaint ID"""
    current_date = datetime.now()
    year = str(current_date.year)[-2:]
    month = f"{current_date.month:02d}"
    day = f"{current_date.day:02d}"
    count = f"{len(st.session_state.complaints) + 1:03d}"
    return f"CMP{year}{month}{day}{count}"

def cancel_complaint(complaint_id):
    """Cancel a complaint"""
    for i, complaint in enumerate(st.session_state.complaints):
        if complaint['id'] == complaint_id:
            st.session_state.complaints[i]['status'] = 'Cancelled'
            st.session_state.complaints[i]['last_update'] = datetime.now()
            st.session_state.complaints[i]['updates'].append({
                'date': datetime.now(),
                'message': 'Complaint cancelled by user.',
                'status': 'Cancelled',
                'updated_by': 'User'
            })
            return True
    return False

def calculate_stats():
    """Calculate complaint statistics"""
    complaints = st.session_state.complaints
    return {
        'total': len(complaints),
        'open': len([c for c in complaints if c['status'] == 'Open']),
        'in_progress': len([c for c in complaints if c['status'] == 'In Progress']),
        'resolved': len([c for c in complaints if c['status'] == 'Resolved']),
        'cancelled': len([c for c in complaints if c['status'] == 'Cancelled']),
        'critical': len([c for c in complaints if c['priority'] == 'Critical'])
    }

def add_chat_message(msg_type, content, actions=None):
    """Add a message to the chat"""
    message = {
        'type': msg_type,
        'content': content,
        'timestamp': datetime.now(),
        'actions': actions or []
    }
    st.session_state.chat_messages.append(message)

def simulate_typing():
    """Simulate AI typing delay"""
    with st.spinner("🤖 Analyzing your issue..."):
        time.sleep(1.5)

def find_auto_resolution(user_input):
    """Find automatic resolution for common issues"""
    lower_input = user_input.lower()
    
    # Direct button text matching first
    button_mappings = {
        'login issues': 'login_issues',
        'login trouble': 'login_issues', 
        'payment issue': 'payment_failed',
        'website problem': 'website_slow',
        'order delay': 'order_delayed',
        'payment failed': 'payment_failed',
        'refund status': 'refund_status',
        'website slow': 'website_slow',
        'order delayed': 'order_delayed',
        'wrong item': 'wrong_item'
    }
    
    # Check for exact button matches first
    if lower_input in button_mappings:
        issue_key = button_mappings[lower_input]
        if issue_key in AUTO_RESOLUTION_KB:
            return issue_key, AUTO_RESOLUTION_KB[issue_key]
    
    # Check each knowledge base entry for keyword matches
    for issue_key, issue_data in AUTO_RESOLUTION_KB.items():
        if any(keyword in lower_input for keyword in issue_data['keywords']):
            return issue_key, issue_data
    
    return None, None

def process_user_input(user_input):
    """Process user input with auto-resolution first"""
    lower_input = user_input.lower()
    
    simulate_typing()
    
    # Handle direct complaint filing requests
    if 'file complaint directly' in lower_input or 'open complaint form' in lower_input:
        handle_file_complaint()
        return
    
    # Handle specific button clicks for common issues
    if lower_input in ['login issues', 'login trouble', 'payment issue', 'website problem', 'order delay', 'payment failed', 'refund status', 'website slow', 'order delayed', 'wrong item']:
        # Force auto-resolution for button clicks
        issue_key, issue_data = find_auto_resolution(lower_input)
        if issue_key and issue_data:
            st.session_state.conversation_context['attempted_solutions'].append(issue_key)
            st.session_state.conversation_context['current_issue'] = issue_key
            add_chat_message('bot', 
                f"🎯 **I found a solution for your issue!**\n\n{issue_data['solution']}\n\n"
                "**Did this help resolve your issue?**", 
                issue_data['actions'] + ['Yes, solved!', 'No, still need help']
            )
            return
    
    # First, try to find an automatic resolution
    issue_key, issue_data = find_auto_resolution(user_input)
    
    if issue_key and issue_data:
        # Track that we attempted an auto-resolution
        if issue_key not in st.session_state.conversation_context['attempted_solutions']:
            st.session_state.conversation_context['attempted_solutions'].append(issue_key)
            st.session_state.conversation_context['current_issue'] = issue_key
            
            # Provide the automatic solution
            add_chat_message('bot', 
                f"🎯 **I found a solution for your issue!**\n\n{issue_data['solution']}\n\n"
                "**Did this help resolve your issue?**", 
                issue_data['actions'] + ['Yes, solved!', 'No, still need help']
            )
            return
    
    # Handle follow-up responses
    if any(phrase in lower_input for phrase in ['yes', 'solved', 'fixed', 'working now', 'thanks']):
        handle_issue_resolved()
        return
    elif any(phrase in lower_input for phrase in ['no', 'still problem', 'not working', 'still need help', 'not solved']):
        handle_escalation()
        return
    
    # Handle traditional bot functions
    if any(keyword in lower_input for keyword in ['start filing complaint', 'file', 'new complaint', 'submit']):
        handle_file_complaint_direct()
    elif any(keyword in lower_input for keyword in ['track', 'status', 'check']):
        handle_track_complaint(user_input)
    elif any(keyword in lower_input for keyword in ['cancel complaint', 'cancel ticket']):
        handle_cancel_request(user_input)
    elif any(keyword in lower_input for keyword in ['category', 'categories', 'types']):
        handle_complaint_categories()
    elif any(keyword in lower_input for keyword in ['dashboard', 'main page']):
        add_chat_message('bot', "You can access your full dashboard by switching to the Dashboard tab. The dashboard has all your complaints, detailed analytics, and more features!")
    elif re.search(r'cmp\d+', lower_input):
        complaint_id = re.search(r'cmp\d+', lower_input, re.IGNORECASE).group().upper()
        handle_specific_complaint_track(complaint_id)
    else:
        handle_general_query_with_suggestions(user_input)

def handle_issue_resolved():
    """Handle when user confirms issue is resolved"""
    add_chat_message('bot',
        "🎉 **Excellent! I'm glad I could help resolve your issue quickly!**\n\n"
        "This is exactly why I'm here - to solve problems instantly without the need for lengthy complaint processes.\n\n"
        "**Benefits of Quick Resolution:**\n"
        "✅ Immediate solution\n"
        "✅ No waiting time\n"
        "✅ No complaint filing needed\n"
        "✅ Available 24/7\n\n"
        "Is there anything else I can help you with today?",
        ['Help with another issue', 'View dashboard', 'Rate this service', 'Nothing else, thanks']
    )
    
    # Reset conversation context
    st.session_state.conversation_context = {'attempted_solutions': [], 'current_issue': None}

def handle_escalation():
    """Handle when auto-resolution doesn't work"""
    current_issue = st.session_state.conversation_context.get('current_issue')
    attempted = st.session_state.conversation_context.get('attempted_solutions', [])
    
    add_chat_message('bot',
        "😔 **I understand the automatic solution didn't resolve your issue.**\n\n"
        "Let me escalate this for you with a formal complaint that will get **human expert attention**.\n\n"
        "**What happens next:**\n"
        "1. 📝 I'll help you file a detailed complaint\n"
        "2. 🎯 It gets priority review by specialists\n"
        "3. 📞 You'll receive personal follow-up\n"
        "4. ⏰ Faster resolution with human expertise\n\n"
        "**Ready to file a complaint for expert resolution?**",
        ['Open complaint form', 'Try different solution', 'Call support instead']
    )

def handle_file_complaint_direct():
    """Handle direct complaint filing request"""
    add_chat_message('bot',
        "📝 **Filing a New Complaint**\n\n"
        "Before we proceed with the complaint form, let me ask:\n\n"
        "**Have you tried basic troubleshooting for your issue?**\n\n"
        "I can provide instant solutions for many common problems like:\n"
        "• Payment failures\n"
        "• Website issues\n"
        "• Order delays\n"
        "• Login problems\n"
        "• Account updates\n\n"
        "Would you like me to try solving your issue first, or do you prefer to file a complaint directly?",
        ['Try solving first', 'File complaint directly', 'Tell me my issue']
    )

def handle_general_query_with_suggestions(user_input):
    """Handle general queries with smart suggestions"""
    # Try to identify the type of issue and suggest solutions
    suggestions = []
    
    if any(word in user_input.lower() for word in ['pay', 'money', 'card', 'bank', 'transaction']):
        suggestions = ['Payment failed', 'Refund status', 'Billing issue']
    elif any(word in user_input.lower() for word in ['web', 'site', 'page', 'login', 'account']):
        suggestions = ['Website slow', 'Login issues', 'Update profile']
    elif any(word in user_input.lower() for word in ['order', 'delivery', 'product', 'item']):
        suggestions = ['Order delayed', 'Wrong item', 'Track order']
    else:
        suggestions = ['Payment issue', 'Website problem', 'Order delay', 'File complaint']
    
    add_chat_message('bot', 
        f"🤔 I understand you're asking about: \"{user_input}\"\n\n"
        "Let me help you find the right solution! I can provide **instant fixes** for many common issues.\n\n"
        "**What best describes your problem?**",
        suggestions
    )

# Keep existing functions (handle_track_complaint, handle_cancel_request, etc.) unchanged
def handle_track_complaint(user_input):
    """Handle complaint tracking request"""
    complaint_id_match = re.search(r'CMP\d+', user_input, re.IGNORECASE)
    
    if complaint_id_match:
        complaint_id = complaint_id_match.group().upper()
        handle_specific_complaint_track(complaint_id)
    else:
        recent_complaints = st.session_state.complaints[:3]
        if recent_complaints:
            complaints_list = '\n'.join([f"• **{c['id']}** - {c['title']} ({c['status']})" for c in recent_complaints])
            add_chat_message('bot',
                f"🔍 Here are your recent complaints:\n\n{complaints_list}\n\n"
                "Click on a complaint ID or type it to get detailed status information.",
                [f"Track {c['id']}" for c in recent_complaints]
            )
        else:
            add_chat_message('bot', "You don't have any complaints yet. Would you like to file your first complaint?", 
                           ['File new complaint'])

def handle_cancel_request(user_input):
    """Handle complaint cancellation request"""
    complaint_id_match = re.search(r'CMP\d+', user_input, re.IGNORECASE)
    
    if complaint_id_match:
        complaint_id = complaint_id_match.group().upper()
        handle_specific_complaint_cancel(complaint_id)
    else:
        active_complaints = [c for c in st.session_state.complaints if c['status'] in ['Open', 'In Progress']]
        if active_complaints:
            complaints_list = '\n'.join([f"• **{c['id']}** - {c['title']} ({c['status']})" for c in active_complaints[:3]])
            add_chat_message('bot',
                f"🚫 Which complaint would you like to cancel?\n\n{complaints_list}\n\n"
                "Please type the complaint ID you want to cancel.",
                [f"Cancel {c['id']}" for c in active_complaints[:3]]
            )
        else:
            add_chat_message('bot', "You don't have any active complaints to cancel.", 
                           ['File new complaint', 'View dashboard'])

def handle_specific_complaint_cancel(complaint_id):
    """Handle cancellation of a specific complaint"""
    complaint = next((c for c in st.session_state.complaints if c['id'].upper() == complaint_id), None)
    
    if complaint:
        if complaint['status'] in ['Resolved', 'Cancelled']:
            add_chat_message('bot', 
                f"❌ Complaint {complaint_id} cannot be cancelled because it's already {complaint['status'].lower()}.",
                ['View complaint details', 'File new complaint']
            )
        else:
            if cancel_complaint(complaint_id):
                add_chat_message('bot',
                    f"✅ **Complaint {complaint_id} has been cancelled successfully.**\n\n"
                    f"**Title**: {complaint['title']}\n"
                    f"**Status**: Cancelled\n"
                    f"**Cancelled on**: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
                    "Is there anything else I can help you with?",
                    ['File new complaint', 'View dashboard', 'Track other complaints']
                )
            else:
                add_chat_message('bot', "❌ Unable to cancel the complaint. Please try again.", 
                               ['Try again', 'Contact support'])
    else:
        add_chat_message('bot',
            f"❌ I couldn't find a complaint with ID \"{complaint_id}\". Please check the spelling and format.",
            ['Show my complaints', 'File new complaint']
        )

def handle_file_complaint():
    """Handle complaint filing request - now with pre-check"""
    st.session_state.show_complaint_form = True
    add_chat_message('bot', 
        "📝 **Opening Complaint Form**\n\n"
        "Since automated solutions didn't resolve your issue, I'm opening the detailed complaint form below.\n\n"
        "**This will ensure:**\n"
        "• Expert human review\n"
        "• Detailed investigation\n"
        "• Priority resolution\n"
        "• Personal follow-up\n\n"
        "Please fill in all the required fields marked with *."
    )

def handle_specific_complaint_track(complaint_id):
    """Handle tracking of a specific complaint"""
    complaint = next((c for c in st.session_state.complaints if c['id'].upper() == complaint_id), None)
    
    if complaint:
        status_icon = '✅' if complaint['status'] == 'Resolved' else '⚡' if complaint['status'] == 'In Progress' else '🚫' if complaint['status'] == 'Cancelled' else '🕒'
        
        response = f"{status_icon} **Complaint Found!**\n\n" \
                  f"**ID**: {complaint['id']}\n" \
                  f"**Title**: {complaint['title']}\n" \
                  f"**Status**: {complaint['status']}\n" \
                  f"**Category**: {complaint['category']}\n" \
                  f"**Priority**: {complaint['priority']}\n" \
                  f"**Filed**: {complaint['created_date'].strftime('%Y-%m-%d')}\n\n"
        
        if complaint['status'] == 'Resolved':
            response += "🎉 Great news! Your complaint has been resolved."
            actions = ['View full details', 'File related complaint']
        elif complaint['status'] == 'Cancelled':
            response += "❌ This complaint has been cancelled."
            actions = ['File new complaint', 'View dashboard']
        else:
            response += f"Your complaint is currently {complaint['status'].lower()}. You'll receive updates via SMS/email."
            actions = ['View full details', 'Cancel this complaint', 'File related complaint']
            
        add_chat_message('bot', response, actions)
    else:
        add_chat_message('bot',
            f"❌ I couldn't find a complaint with ID \"{complaint_id}\". Please check the spelling and format.",
            ['Show my complaints', 'File new complaint']
        )

def handle_complaint_categories():
    """Handle request for complaint categories"""
    categories_text = "📋 **Available Complaint Categories:**\n\n"
    for category, subcategories in CATEGORY_MAP.items():
        categories_text += f"**{category}**\n"
        for sub in subcategories:
            categories_text += f"   • {sub}\n"
        categories_text += "\n"
    
    categories_text += "💡 **Pro Tip**: Try describing your issue to me first - I might have an instant solution!"
    
    add_chat_message('bot', categories_text, list(CATEGORY_MAP.keys())[:4])

def render_dashboard():
    """Render the main dashboard"""
    st.markdown("""
    <style>
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    @keyframes fadeInUp {
        0% {
            opacity: 0;
            transform: translateY(30px);
        }
        100% {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes bounce {
        0%, 20%, 50%, 80%, 100% {
            transform: translateY(0);
        }
        40% {
            transform: translateY(-10px);
        }
        60% {
            transform: translateY(-5px);
        }
    }
    
    @keyframes glow {
        0% { text-shadow: 0 0 5px rgba(255,255,255,0.3); }
        50% { text-shadow: 0 0 20px rgba(255,255,255,0.6), 0 0 30px rgba(255,255,255,0.4); }
        100% { text-shadow: 0 0 5px rgba(255,255,255,0.3); }
    }
    
    .animated-header {
        background: linear-gradient(-45deg, #1e40af, #2563eb, #3b82f6, #1d4ed8);
        background-size: 400% 400%;
        animation: gradientShift 8s ease infinite;
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(37, 99, 235, 0.3);
        position: relative;
        overflow: hidden;
    }
    
    .animated-header::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
        animation: shimmer 3s infinite;
    }
    
    @keyframes shimmer {
        0% { left: -100%; }
        100% { left: 100%; }
    }
    
    .main-title {
        color: white;
        font-size: 2.8rem;
        margin-bottom: 0.5rem;
        animation: fadeInUp 1s ease-out, glow 2s ease-in-out infinite;
        font-weight: 700;
        position: relative;
        z-index: 1;
    }
    
    .puzzle-icon {
        display: inline-block;
        animation: bounce 2s infinite;
        margin-right: 10px;
        font-size: 3rem;
    }
    
    .subtitle {
        color: #bfdbfe;
        font-size: 1.2rem;
        margin: 0;
        animation: fadeInUp 1s ease-out 0.3s both;
        position: relative;
        z-index: 1;
        font-weight: 400;
    }
    </style>
    
    <div class="animated-header">
        <h1 class="main-title">
            <span class="puzzle-icon">🧩</span>FixFlow
        </h1>
        <p class="subtitle">Turning complaints into quick solutions</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Stats cards
    stats = calculate_stats()
    
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    
    with col1:
        st.metric("📋 Total", stats['total'])
    with col2:
        st.metric("🕒 Open", stats['open'])
    with col3:
        st.metric("⚡ In Progress", stats['in_progress'])
    with col4:
        st.metric("✅ Resolved", stats['resolved'])
    with col5:
        st.metric("🚫 Cancelled", stats['cancelled'])
    with col6:
        st.metric("🚨 Critical", stats['critical'])
    
    st.markdown("---")
    
    # Recent complaints
    st.subheader("Recent Complaints")
    
    if not st.session_state.complaints:
        st.info("No complaints found. Use the AI Assistant to get instant solutions or file complaints when needed!")
    else:
        for complaint in st.session_state.complaints[:5]:
            with st.container():
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    st.markdown(f"**{complaint['title']}**")
                    st.text(f"ID: {complaint['id']} • {complaint['category']}")
                    st.text(f"Created: {complaint['created_date'].strftime('%Y-%m-%d')}")
                
                with col2:
                    # Status badge
                    status_color = {
                        'Open': 'orange',
                        'In Progress': 'blue', 
                        'Resolved': 'green',
                        'Cancelled': 'red'
                    }.get(complaint['status'], 'gray')
                    
                    st.markdown(f"<span style='background-color: {status_color}; color: white; padding: 4px 8px; border-radius: 12px; font-size: 0.8rem;'>{complaint['status']}</span>", unsafe_allow_html=True)
                    
                    priority_color = {
                        'Critical': 'red',
                        'High': 'orange',
                        'Medium': 'gold',
                        'Low': 'green'
                    }.get(complaint['priority'], 'gray')
                    
                    st.markdown(f"<span style='color: {priority_color}; font-size: 0.8rem;'>{complaint['priority']} Priority</span>", unsafe_allow_html=True)
                
                with col3:
                    if complaint['status'] in ['Open', 'In Progress']:
                        if st.button(f"Cancel", key=f"cancel_{complaint['id']}", type="secondary"):
                            if cancel_complaint(complaint['id']):
                                st.success(f"Complaint {complaint['id']} cancelled successfully!")
                                st.rerun()
                
                st.markdown("---")

def render_complaint_form():
    """Render complaint submission form"""
    st.header("📝 File New Complaint")
    
    # Initialize form state if not exists
    if 'form_category' not in st.session_state:
        st.session_state.form_category = ""
    
    # Category selection outside the form to enable dynamic subcategory
    st.subheader("Step 1: Select Category")
    category = st.selectbox("Category *", 
                           options=[""] + list(CATEGORY_MAP.keys()),
                           key="category_selector")
    
    # Update session state when category changes
    if category != st.session_state.form_category:
        st.session_state.form_category = category
    
    # Show subcategory if category is selected
    subcategory = ""
    if category and category in CATEGORY_MAP:
        st.subheader("Step 2: Select Subcategory (Optional)")
        subcategory = st.selectbox("Subcategory", 
                                 options=[""] + CATEGORY_MAP[category],
                                 key="subcategory_selector")
    
    # Only show the main form if category is selected
    if category:
        st.subheader("Step 3: Fill Complaint Details")
        
        with st.form("complaint_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                title = st.text_input("Complaint Title *")
                location = st.text_input("Location")
                priority = st.selectbox("Priority", options=["Low", "Medium", "High", "Critical"], index=1)
            
            with col2:
                name = st.text_input("Your Name *")
                phone = st.text_input("Phone Number *")
                email = st.text_input("Email")
                address = st.text_area("Address", height=80)
            
            description = st.text_area("Description *", height=100)
            
            submitted = st.form_submit_button("Submit Complaint", type="primary")
            
            if submitted:
                if not all([title, category, description, name, phone]):
                    st.error("Please fill in all required fields: Title, Category, Description, Name, and Phone number.")
                else:
                    # Create new complaint
                    complaint_id = generate_complaint_id()
                    new_complaint = {
                        'id': complaint_id,
                        'title': title,
                        'description': description,
                        'category': category,
                        'subcategory': subcategory,
                        'status': 'Open',
                        'priority': priority,
                        'urgency': 'Medium',
                        'created_date': datetime.now(),
                        'last_update': datetime.now(),
                        'expected_resolution': datetime.now() + timedelta(days=7),
                        'assigned_to': 'Pending Assignment',
                        'contact_info': {
                            'name': name,
                            'phone': phone,
                            'email': email,
                            'address': address
                        },
                        'location': location,
                        'updates': [{
                            'date': datetime.now(),
                            'message': 'Complaint submitted successfully. Under review.',
                            'status': 'Open',
                            'updated_by': 'System'
                        }]
                    }
                    
                    # Add to session state
                    st.session_state.complaints.insert(0, new_complaint)
                    
                    # Reset form state
                    st.session_state.form_category = ""
                    
                    st.success(f"🎉 Complaint submitted successfully! Your complaint ID is: **{complaint_id}**")
                    st.info("You'll receive SMS/Email updates. You can track your complaint using the ID above.")
                    
                    time.sleep(2)
    else:
        st.info("👆 Please select a category first to continue with the complaint form.")

def load_lottie_file(path):
    """Load Lottie animation from file"""
    try:
        with open(path, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return None

def play_audio(path):
    """Play audio file using embedded HTML"""
    try:
        with open(path, "rb") as audio_file:
            audio_bytes = audio_file.read()
            encoded = base64.b64encode(audio_bytes).decode()
            audio_html = f"""
            <audio autoplay>
                <source src="data:audio/mp3;base64,{encoded}" type="audio/mp3">
            </audio>
            """
            st.markdown(audio_html, unsafe_allow_html=True)
    except FileNotFoundError:
        st.error(f"Audio file not found: {path}")

def speak_text(text):
    """Speak text using browser's TTS"""
    st.markdown(
        f"""
        <script>
        var msg = new SpeechSynthesisUtterance("{text}");
        window.speechSynthesis.speak(msg);
        </script>
        """,
        unsafe_allow_html=True
    )

def render_chatbot():
    """Render the AI chatbot interface"""
    st.header("🤖 Intelligent AI Assistant")
    
    # Enhanced greeting for smart resolution capabilities
    if 'greeting_shown' not in st.session_state:
        st.session_state.greeting_shown = False
    
    if not st.session_state.greeting_shown:
        # Create an empty container to hold the greeting elements
        greeting_placeholder = st.empty()
        
        with greeting_placeholder.container():
            # Show greeting animation and text
            lottie_json = load_lottie_file("ai_assistant.json")
            if lottie_json:
                st_lottie(lottie_json, height=300)
            
            st.markdown("### 🚀 Smart Problem Solver Ready!")
            st.markdown("**I can instantly resolve most issues without filing complaints!**")
            
            # Play audio and TTS only once
            if 'played' not in st.session_state or not st.session_state.played:
                play_audio("welcome_song.mp3") 
                speak_text("I'm your smart FixFlow AI Assistant! I can solve most issues instantly!")
                st.session_state.played = True

        time.sleep(6) 
        
        # Clear the greeting placeholder
        greeting_placeholder.empty()
        
        # Set the flag to true so the greeting doesn't show on subsequent reruns
        st.session_state.greeting_shown = True

    # Display chat messages
    chat_container = st.container()
    
    with chat_container:
        for message in st.session_state.chat_messages:
            if message['type'] == 'user':
                st.markdown(f"""
                <div style="text-align: right; margin: 10px 0;">
                    <div style="background-color: #2563eb; color: white; padding: 10px; 
                                border-radius: 15px; display: inline-block; max-width: 70%;">
                        {message['content']}
                    </div>
                    <div style="font-size: 0.7rem; color: gray; margin-top: 2px;">
                        {message['timestamp'].strftime('%H:%M')}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style="text-align: left; margin: 10px 0;">
                    <div style="background-color: white; border: 1px solid #e5e7eb; padding: 10px; 
                                border-radius: 15px; display: inline-block; max-width: 70%; color: black;">
                        {message['content']}
                    </div>
                    <div style="font-size: 0.7rem; color: gray; margin-top: 2px;">
                        {message['timestamp'].strftime('%H:%M')}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Action buttons
                if message['actions']:
                    cols = st.columns(len(message['actions']))
                    for i, action in enumerate(message['actions']):
                        with cols[i]:
                            # Create unique key using message timestamp and action index
                            unique_key = f"action_{message['timestamp'].strftime('%Y%m%d_%H%M%S_%f')}_{i}"
                            if st.button(action, key=unique_key):
                                add_chat_message('user', action)
                                process_user_input(action)
    
    # Complaint form (only shows when auto-resolution fails)
    if st.session_state.show_complaint_form:
        st.markdown("---")
        st.subheader("📝 Expert Complaint Filing")
        st.markdown("*Since automatic resolution wasn't sufficient, this complaint will receive priority expert attention.*")
        
        # Initialize chat form state if not exists
        if 'chat_form_category' not in st.session_state:
            st.session_state.chat_form_category = ""
        
        # Category selection outside the form for dynamic subcategory in chat
        st.markdown("**Step 1: Select Category**")
        category = st.selectbox("Category *", 
                               options=[""] + list(CATEGORY_MAP.keys()),
                               key="chat_category_selector")
        
        # Update session state when category changes
        if category != st.session_state.chat_form_category:
            st.session_state.chat_form_category = category
        
        subcategory = ""
        if category and category in CATEGORY_MAP:
            st.markdown("**Step 2: Select Subcategory **")
            subcategory = st.selectbox("Subcategory", 
                                     options=[""] + CATEGORY_MAP[category],
                                     key="chat_subcategory_selector")
        
        if category:
            st.markdown("**Step 3: Fill Complaint Details**")
            
            with st.form("complaint_form_chat"):
                col1, col2 = st.columns(2)
                
                with col1:
                    title = st.text_input("Complaint Title *")
                    location = st.text_input("Location")
                    priority = st.selectbox("Priority", options=["Low", "Medium", "High", "Critical"], index=2)  # Default to High since auto-resolution failed
                
                with col2:
                    name = st.text_input("Your Name *")
                    phone = st.text_input("Phone Number *")
                    email = st.text_input("Email")
                    address = st.text_area("Address", height=80)
                
                # Pre-populate description with context if available
                default_desc = ""
                if st.session_state.conversation_context.get('current_issue'):
                    default_desc = f"Issue persists after trying automatic resolution for: {st.session_state.conversation_context['current_issue']}\n\n"
                
                description = st.text_area("Description *", value=default_desc, height=100)
                
                col_submit, col_cancel = st.columns([1, 1])
                
                with col_submit:
                    submitted = st.form_submit_button("Submit Expert Complaint", type="primary")
                
                with col_cancel:
                    cancelled = st.form_submit_button("Cancel")
                
                if cancelled:
                    st.session_state.show_complaint_form = False
                    st.session_state.chat_form_category = ""
                    st.session_state.conversation_context = {'attempted_solutions': [], 'current_issue': None}
                    add_chat_message('bot', "Complaint form cancelled. Would you like me to try a different automatic solution?", 
                                   ['Try different solution', 'Track existing complaint', 'Show categories'])
                
                if submitted:
                    if not all([title, category, description, name, phone]):
                        st.error("Please fill in all required fields: Title, Category, Description, Name, and Phone number.")
                    else:
                        # Create new complaint with higher priority due to failed auto-resolution
                        complaint_id = generate_complaint_id()
                        new_complaint = {
                            'id': complaint_id,
                            'title': title,
                            'description': description,
                            'category': category,
                            'subcategory': subcategory,
                            'status': 'Open',
                            'priority': priority,
                            'urgency': 'High',  # Higher urgency since auto-resolution failed
                            'created_date': datetime.now(),
                            'last_update': datetime.now(),
                            'expected_resolution': datetime.now() + timedelta(days=5),  # Faster resolution
                            'assigned_to': 'Priority Queue',
                            'contact_info': {
                                'name': name,
                                'phone': phone,
                                'email': email,
                                'address': address
                            },
                            'location': location,
                            'updates': [{
                                'date': datetime.now(),
                                'message': 'Priority complaint submitted after auto-resolution attempt. Assigned to expert team for immediate review.',
                                'status': 'Open',
                                'updated_by': 'AI System'
                            }]
                        }
                        
                        # Add to session state
                        st.session_state.complaints.insert(0, new_complaint)
                        st.session_state.show_complaint_form = False
                        st.session_state.chat_form_category = ""
                        
                        # Reset conversation context
                        st.session_state.conversation_context = {'attempted_solutions': [], 'current_issue': None}
                        
                        # Add success message to chat
                        success_message = f"🎉 **Priority Complaint Submitted Successfully!**\n\n" \
                                        f"**Complaint ID**: {complaint_id}\n" \
                                        f"**Title**: {title}\n" \
                                        f"**Status**: Open (Priority Queue)\n" \
                                        f"**Expected Resolution**: 5 days (expedited)\n" \
                                        f"**Assigned**: Expert Team\n\n" \
                                        f"✅ **Your complaint has been escalated to our expert team** since automatic resolution wasn't sufficient.\n\n" \
                                        f"📱 You'll receive priority SMS/Email updates.\n" \
                                        f"📞 Expect a personal follow-up call within 24 hours.\n\n" \
                                        f"Is there anything else I can help you with?"
                        
                        add_chat_message('bot', success_message, 
                                       ['Track this complaint', 'Help with another issue', 'View dashboard'])
        else:
            st.info("👆 Please select a category first to continue with the complaint form.")
            
            # Show cancel option even when no category selected
            if st.button("Cancel", key="cancel_no_category"):
                st.session_state.show_complaint_form = False
                st.session_state.conversation_context = {'attempted_solutions': [], 'current_issue': None}
                add_chat_message('bot', "Complaint form cancelled. Let me know if you'd like to try automatic solutions for your issue!", 
                               ['Help with common issues', 'Track existing complaint', 'Show categories'])
    
    # Chat input
    st.markdown("---")
    
    # Show helpful tips
    st.markdown("""
    <div style="background-color: #f0f9ff; padding: 15px; border-radius: 10px; border-left: 4px solid #0ea5e9;">
        <h4 style="margin: 0 0 10px 0; color: #0369a1;">💡 Pro Tips for Faster Resolution</h4>
        <ul style="margin: 0; color: #0369a1;">
            <li><strong>Try me first!</strong> I can solve 80% of issues instantly</li>
            <li>Describe your problem clearly (e.g., "payment failed" or "website slow")</li>
            <li>I only create complaints when automatic solutions don't work</li>
            <li>Priority complaints get expert attention within 24 hours</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("chat_form", clear_on_submit=True):
        col1, col2 = st.columns([4, 1])
        with col1:
            user_input = st.text_input("💬 Describe your issue and I'll try to solve it instantly...", key="chat_input")
        with col2:
            send_button = st.form_submit_button("Send", type="primary")
        
        if send_button and user_input.strip():
            add_chat_message('user', user_input)
            process_user_input(user_input)

def main():
    """Main application function"""
    # Sidebar navigation
    st.sidebar.title("🧩 FixFlow User Dashboard")
    
    # Navigation
    page = st.sidebar.radio(
        "Navigation",
        ["📊 Dashboard", "🤖 Smart AI Assistant"],
        key="navigation"
    )
    
    # Sidebar stats and info
    sidebar_metrics_placeholder = st.sidebar.empty()
    main_content_placeholder = st.empty()
    
    if page == "📊 Dashboard":
        with sidebar_metrics_placeholder.container():
            st.sidebar.markdown("### Quick Stats")
            stats = calculate_stats()
            st.sidebar.metric("Total Complaints", stats['total'])
            st.sidebar.metric("Open Cases", stats['open'])
            st.sidebar.metric("Resolved Cases", stats['resolved'])
            st.sidebar.metric("Cancelled Cases", stats['cancelled'])
            
            # Show auto-resolution stats if available
            auto_resolved = sum(1 for _ in st.session_state.conversation_context.get('attempted_solutions', []))
            if auto_resolved > 0:
                st.sidebar.metric("🤖 Auto-Resolved", auto_resolved)
        
        with main_content_placeholder.container():
            render_dashboard()
            
    elif page == "🤖 Smart AI Assistant":
        with sidebar_metrics_placeholder.container():
            st.sidebar.markdown("### 🚀 Smart Features")
            st.sidebar.markdown("✅ **Instant Problem Solving**")
            st.sidebar.markdown("✅ **24/7 Availability**") 
            st.sidebar.markdown("✅ **No Wait Time**")
            st.sidebar.markdown("✅ **Expert Escalation**")
            st.sidebar.markdown("✅ **Priority Complaints**")
            
            st.sidebar.markdown("---")
            st.sidebar.markdown("### 📈 Success Rate")
            st.sidebar.markdown("🎯 **80%** issues resolved instantly")
            st.sidebar.markdown("⚡ **90%** faster than traditional filing")
        
        with main_content_placeholder.container():
            render_chatbot()
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("💡 **Smart Resolution First!**")
    st.sidebar.markdown("The AI tries to solve your issue instantly before creating any complaints.")

if __name__ == "__main__":
    main()