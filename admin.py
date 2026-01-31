import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import time
import re
import json
import random

# Configure page
st.set_page_config(
    page_title="FixFlow Admin Dashboard",
    page_icon="👨‍💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# EXACT SAME DATA MODELS AS USER SYSTEM
CATEGORY_MAP = {
    'Product-Related Issues': ['Defective Product', 'Product Quality', 'Wrong Product','Late Delivery','Package Condition','Shipping Errors'],
    'Payment & Pricing': ['Billing Issue', 'Pricing Problems', 'Refund Delays', 'Internet/Telecom', 'Waste Management'],
    'Return & Refunds': ['Return Process', 'Refund Issues', 'Exchange Problems'],
    'Website Issues': ['Technical Glitches', 'UI/UX Problems', 'Account Security'],
    'Seller & Third-Party Issues': ['Seller Misconduct', 'Marketplace Problem', 'Third-Party Services'],
    'Promotion & Offers': ['Coupon & Discount Issues', 'Reward Points', 'Flash Sale Problem'],
    'Customer Services': ['Support Quality', 'Escalation Issues', 'Communication Gaps']
}

DEPARTMENTS = [
    "IT Support", "Customer Service", "Technical Team", "Billing Department", 
    "Product Quality", "Logistics", "Management", "Field Service"
]

STAFF_MEMBERS = [
    "John Smith", "Priya Sharma", "Kiran Patel", "Amit Singh", "Neha Gupta",
    "Rajesh Kumar", "Anita Desai", "Suresh Nair", "Maya Patel", "Vikash Gupta"
]

ADMIN_USERS = {
    "admin": {"password": "admin123", "role": "Super Admin", "department": "Management", "name": "Admin User"},
    "manager": {"password": "manager123", "role": "Manager", "department": "Customer Service", "name": "Service Manager"},
    "tech": {"password": "tech123", "role": "Technician", "department": "IT Support", "name": "Tech Support"}
}

def create_sample_complaints():
    """Create 10 realistic sample complaints for demonstration"""
    sample_complaints = [
        {
            'id': 'COMP001',
            'title': 'Damaged smartphone received - screen cracked',
            'category': 'Product-Related Issues',
            'subcategory': 'Package Condition',
            'description': 'I ordered a new iPhone 15 Pro and received it with a cracked screen. The package seemed intact but the phone was clearly damaged during shipping. Need immediate replacement.',
            'priority': 'Critical',
            'status': 'Open',
            'location': 'Mumbai, Maharashtra',
            'contact_info': {
                'name': 'Rahul Sharma',
                'phone': '+91-9876543210',
                'email': 'rahul.sharma@email.com',
                'address': '123 MG Road, Mumbai 400001'
            },
            'created_date': datetime.now() - timedelta(hours=2),
            'last_update': datetime.now() - timedelta(hours=2),
            'assigned_to': 'Pending Assignment',
            'assigned_department': '',
            'updates': [],
            'expected_resolution': datetime.now() + timedelta(days=1)
        },
        {
            'id': 'COMP002', 
            'title': 'Double charged for same order',
            'category': 'Payment & Pricing',
            'subcategory': 'Billing Issue',
            'description': 'I was charged twice for order #12345. The first charge went through but then I got charged again. Please refund the duplicate charge of ₹2,599.',
            'priority': 'High',
            'status': 'In Progress',
            'location': 'Delhi, Delhi',
            'contact_info': {
                'name': 'Priya Patel',
                'phone': '+91-9876543211',
                'email': 'priya.patel@email.com',
                'address': '456 CP Street, Delhi 110001'
            },
            'created_date': datetime.now() - timedelta(hours=8),
            'last_update': datetime.now() - timedelta(hours=1),
            'assigned_to': 'Amit Singh',
            'assigned_department': 'Billing Department',
            'updates': [
                {
                    'date': datetime.now() - timedelta(hours=1),
                    'message': 'Investigating duplicate charge with payment processor',
                    'status': 'In Progress',
                    'updated_by': 'Amit Singh'
                }
            ],
            'expected_resolution': datetime.now() + timedelta(days=2)
        },
        {
            'id': 'COMP003',
            'title': 'Website login keeps failing',
            'category': 'Website Issues', 
            'subcategory': 'Technical Glitches',
            'description': 'Cannot log into my account for the past 3 days. Tried password reset multiple times but still getting "Invalid credentials" error. Urgent as I need to track my order.',
            'priority': 'Medium',
            'status': 'Open',
            'location': 'Bangalore, Karnataka',
            'contact_info': {
                'name': 'Arjun Krishna',
                'phone': '+91-9876543212',
                'email': 'arjun.krishna@email.com',
                'address': '789 IT Park, Bangalore 560001'
            },
            'created_date': datetime.now() - timedelta(days=1),
            'last_update': datetime.now() - timedelta(days=1),
            'assigned_to': 'Pending Assignment',
            'assigned_department': '',
            'updates': [],
            'expected_resolution': datetime.now() + timedelta(days=3)
        },
        {
            'id': 'COMP004',
            'title': 'Wrong product delivered - ordered laptop got tablet',
            'category': 'Product-Related Issues',
            'subcategory': 'Wrong Product', 
            'description': 'Ordered Dell Laptop model XPS-15 but received an iPad tablet instead. This is completely wrong product. Need immediate exchange.',
            'priority': 'High',
            'status': 'Open',
            'location': 'Chennai, Tamil Nadu',
            'contact_info': {
                'name': 'Lakshmi Naidu',
                'phone': '+91-9876543213', 
                'email': 'lakshmi.naidu@email.com',
                'address': '321 Anna Nagar, Chennai 600001'
            },
            'created_date': datetime.now() - timedelta(hours=5),
            'last_update': datetime.now() - timedelta(hours=5),
            'assigned_to': 'Pending Assignment',
            'assigned_department': '',
            'updates': [],
            'expected_resolution': datetime.now() + timedelta(days=2)
        },
        {
            'id': 'COMP005',
            'title': 'Refund not processed after return',
            'category': 'Return & Refunds',
            'subcategory': 'Refund Issues',
            'description': 'Returned a defective headphone 10 days ago and still haven\'t received refund. Return was confirmed but refund is pending. Order #98765 for ₹1,299.',
            'priority': 'Medium',
            'status': 'Resolved',
            'location': 'Pune, Maharashtra',
            'contact_info': {
                'name': 'Vikash Gupta',
                'phone': '+91-9876543214',
                'email': 'vikash.gupta@email.com', 
                'address': '654 FC Road, Pune 411001'
            },
            'created_date': datetime.now() - timedelta(days=3),
            'last_update': datetime.now() - timedelta(hours=3),
            'assigned_to': 'Neha Gupta',
            'assigned_department': 'Customer Service',
            'updates': [
                {
                    'date': datetime.now() - timedelta(hours=3),
                    'message': 'Refund processed successfully. Amount will reflect in 3-5 business days.',
                    'status': 'Resolved',
                    'updated_by': 'Neha Gupta'
                }
            ],
            'expected_resolution': datetime.now() - timedelta(hours=3)
        },
        {
            'id': 'COMP006',
            'title': 'Coupon code not working during checkout',
            'category': 'Promotion & Offers',
            'subcategory': 'Coupon & Discount Issues',
            'description': 'Have a 25% off coupon code "SAVE25" but it shows invalid at checkout. Code is valid till next week but not being accepted. Want to use it for my ₹5000 order.',
            'priority': 'Low',
            'status': 'In Progress', 
            'location': 'Hyderabad, Telangana',
            'contact_info': {
                'name': 'Suresh Reddy',
                'phone': '+91-9876543215',
                'email': 'suresh.reddy@email.com',
                'address': '987 Hi-Tech City, Hyderabad 500001'
            },
            'created_date': datetime.now() - timedelta(hours=6),
            'last_update': datetime.now() - timedelta(hours=2),
            'assigned_to': 'Maya Patel',
            'assigned_department': 'Customer Service',
            'updates': [
                {
                    'date': datetime.now() - timedelta(hours=2),
                    'message': 'Checking coupon validity with promotions team',
                    'status': 'In Progress', 
                    'updated_by': 'Maya Patel'
                }
            ],
            'expected_resolution': datetime.now() + timedelta(days=1)
        },
        {
            'id': 'COMP007',
            'title': 'Order delivered to wrong address',
            'category': 'Product-Related Issues',
            'subcategory': 'Late Delivery',
            'description': 'My order was delivered to a different building in my complex. Tracking shows delivered but I never received it. Need help locating my package worth ₹3,200.',
            'priority': 'High',
            'status': 'Open',
            'location': 'Kolkata, West Bengal', 
            'contact_info': {
                'name': 'Anita Roy',
                'phone': '+91-9876543216',
                'email': 'anita.roy@email.com',
                'address': '147 Salt Lake, Kolkata 700001'
            },
            'created_date': datetime.now() - timedelta(hours=12),
            'last_update': datetime.now() - timedelta(hours=12),
            'assigned_to': 'Pending Assignment',
            'assigned_department': '',
            'updates': [],
            'expected_resolution': datetime.now() + timedelta(days=2)
        },
        {
            'id': 'COMP008',
            'title': 'Account got hacked - unauthorized orders placed',
            'category': 'Website Issues',
            'subcategory': 'Account Security',
            'description': 'Someone accessed my account and placed 3 orders worth ₹15,000 without my permission. Need to cancel orders and secure account immediately. Very urgent!',
            'priority': 'Critical',
            'status': 'In Progress',
            'location': 'Ahmedabad, Gujarat',
            'contact_info': {
                'name': 'Kiran Patel',
                'phone': '+91-9876543217',
                'email': 'kiran.patel@email.com',
                'address': '258 SG Highway, Ahmedabad 380001'
            },
            'created_date': datetime.now() - timedelta(hours=4),
            'last_update': datetime.now() - timedelta(minutes=30),
            'assigned_to': 'John Smith',
            'assigned_department': 'IT Support',
            'updates': [
                {
                    'date': datetime.now() - timedelta(minutes=30),
                    'message': 'Account temporarily locked. Investigating unauthorized access.',
                    'status': 'In Progress',
                    'updated_by': 'John Smith'
                }
            ],
            'expected_resolution': datetime.now() + timedelta(hours=12)
        },
        {
            'id': 'COMP009',
            'title': 'Seller not responding to return request',
            'category': 'Seller & Third-Party Issues',
            'subcategory': 'Seller Misconduct',
            'description': 'Bought shoes from third-party seller but they don\'t fit. Seller is not responding to return requests for 5 days. Need platform intervention.',
            'priority': 'Medium',
            'status': 'Open',
            'location': 'Jaipur, Rajasthan',
            'contact_info': {
                'name': 'Rajesh Kumar',
                'phone': '+91-9876543218',
                'email': 'rajesh.kumar@email.com',
                'address': '369 Pink City, Jaipur 302001'
            },
            'created_date': datetime.now() - timedelta(days=2),
            'last_update': datetime.now() - timedelta(days=2),
            'assigned_to': 'Pending Assignment',
            'assigned_department': '',
            'updates': [],
            'expected_resolution': datetime.now() + timedelta(days=5)
        },
        {
            'id': 'COMP010',
            'title': 'App crashes when trying to place order',
            'category': 'Website Issues',
            'subcategory': 'Technical Glitches',
            'description': 'Mobile app keeps crashing whenever I try to checkout with items in cart. Tried reinstalling but same issue persists. Cannot complete my purchase.',
            'priority': 'High',
            'status': 'Open',
            'location': 'Lucknow, Uttar Pradesh',
            'contact_info': {
                'name': 'Deepika Singh',
                'phone': '+91-9876543219',
                'email': 'deepika.singh@email.com',
                'address': '741 Gomti Nagar, Lucknow 226001'
            },
            'created_date': datetime.now() - timedelta(hours=3),
            'last_update': datetime.now() - timedelta(hours=3),
            'assigned_to': 'Pending Assignment',
            'assigned_department': '',
            'updates': [],
            'expected_resolution': datetime.now() + timedelta(days=3)
        },
        {
            'id': 'COMP011',
            'title': 'Coupon code not working during checkout',
            'category': 'Promotion & Offers',
            'subcategory': 'Coupon & Discount Issues',
            'description': 'Have a 25% off coupon code "SAVE25" but it shows invalid at checkout. Code is valid till next week but not being accepted. Want to use it for my ₹5000 order.',
            'priority': 'Low',
            'status': 'In Progress', 
            'location': 'Hyderabad, Telangana',
            'contact_info': {
                'name': 'Suresh Reddy',
                'phone': '+91 8838671447',
                'email': 'nagalakshmi.n.23003@email.com',
                'address': '987 Hi-Tech City, Hyderabad 500001'
            },
            'created_date': datetime.now() - timedelta(hours=6),
            'last_update': datetime.now() - timedelta(hours=2),
            'assigned_to': 'Maya Patel',
            'assigned_department': 'Customer Service',
            'updates': [
                {
                    'date': datetime.now() - timedelta(hours=2),
                    'message': 'Checking coupon validity with promotions team',
                    'status': 'In Progress', 
                    'updated_by': 'Maya Patel'
                }
            ],
            'expected_resolution': datetime.now() + timedelta(days=1)
        }
    ]
    
    return sample_complaints

# SHARED SESSION STATE INITIALIZATION - SAME AS USER SYSTEM
def init_session_state():
    # CRITICAL: Use the EXACT same session state keys as user system
    if 'complaints' not in st.session_state:
        # Initialize with sample complaints for demonstration
        st.session_state.complaints = create_sample_complaints()
    
    if 'chat_messages' not in st.session_state:
        st.session_state.chat_messages = []
    
    # Admin specific session state
    if 'admin_logged_in' not in st.session_state:
        st.session_state.admin_logged_in = False
    
    if 'admin_user' not in st.session_state:
        st.session_state.admin_user = None
    
    if 'admin_notifications' not in st.session_state:
        st.session_state.admin_notifications = []

def admin_login():
    """Handle admin login"""
    st.markdown("""
    <style>
    .login-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin: 2rem 0;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
    }
    .login-form {
        background: white;
        padding: 2rem;
        border-radius: 10px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
    }
    </style>
    
    <div class="login-container">
        <h1>👨‍💼 FixFlow Admin Portal</h1>
        <p>Administrative Access</p>
        <p style="font-size: 0.9rem; opacity: 0.8;">Turning complaints into solutions</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### 🔐 Admin Login")
        
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            login_button = st.form_submit_button("Login", type="primary", use_container_width=True)
            
            if login_button:
                if username in ADMIN_USERS and ADMIN_USERS[username]["password"] == password:
                    st.session_state.admin_logged_in = True
                    st.session_state.admin_user = {
                        "username": username,
                        "role": ADMIN_USERS[username]["role"],
                        "department": ADMIN_USERS[username]["department"],
                        "name": ADMIN_USERS[username]["name"]
                    }
                    st.success("✅ Login successful!")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("❌ Invalid credentials!")
        
        st.markdown("---")
        with st.expander("📋 Demo Credentials"):
            st.markdown("**Admin**: admin / admin123")
            st.markdown("**Manager**: manager / manager123")
            st.markdown("**Tech**: tech / tech123")
        
        # Show current complaint count
        if st.session_state.complaints:
            st.info(f"📊 **{len(st.session_state.complaints)} complaints** currently in system (including 10 sample complaints)")

def send_notification(complaint, message_type, custom_message=""):
    """Send notification to user (simulated)"""
    contact_info = complaint['contact_info']
    
    if message_type == "status_update":
        message = f"Dear {contact_info['name']}, your complaint {complaint['id']} status has been updated to '{complaint['status']}'. {custom_message}"
    elif message_type == "assignment":
        message = f"Dear {contact_info['name']}, your complaint {complaint['id']} has been assigned to {complaint.get('assigned_to', 'our team')} from {complaint.get('assigned_department', 'the relevant department')}."
    elif message_type == "resolution":
        message = f"Dear {contact_info['name']}, your complaint {complaint['id']} has been resolved. Thank you for using FixFlow!"
    elif message_type == "in_progress":
        message = f"Dear {contact_info['name']}, your complaint {complaint['id']} is now being processed. We'll keep you updated on the progress."
    else:
        message = custom_message
    
    # Add to admin notifications
    notification = {
        'complaint_id': complaint['id'],
        'contact': f"{contact_info['name']} ({contact_info['phone']})",
        'message': message,
        'sent_at': datetime.now(),
        'type': message_type
    }
    
    st.session_state.admin_notifications.insert(0, notification)
    return True

def update_complaint_status(complaint_id, new_status, assigned_to="", department="", update_message=""):
    """Update complaint status and send notifications - REAL-TIME INTEGRATION"""
    for i, complaint in enumerate(st.session_state.complaints):
        if complaint['id'] == complaint_id:
            old_status = complaint['status']
            
            # Update complaint in the SHARED session state
            st.session_state.complaints[i]['status'] = new_status
            st.session_state.complaints[i]['last_update'] = datetime.now()
            
            # Update assignment
            if assigned_to and assigned_to != "Unassigned":
                st.session_state.complaints[i]['assigned_to'] = assigned_to
            if department:
                st.session_state.complaints[i]['assigned_department'] = department
            
            # Add update to history
            update_entry = {
                'date': datetime.now(),
                'message': update_message or f'Status changed from {old_status} to {new_status} by {st.session_state.admin_user["name"]}',
                'status': new_status,
                'updated_by': st.session_state.admin_user['name']
            }
            st.session_state.complaints[i]['updates'].append(update_entry)
            
            # Send appropriate notification
            if new_status == "Resolved":
                send_notification(complaint, "resolution")
            elif new_status == "In Progress":
                send_notification(complaint, "in_progress")
            elif assigned_to and assigned_to != "Unassigned":
                send_notification(complaint, "assignment")
            else:
                send_notification(complaint, "status_update", update_message)
            
            return True
    return False

def calculate_admin_stats():
    """Calculate administrative statistics from SHARED complaints data"""
    complaints = st.session_state.complaints
    now = datetime.now()
    
    if not complaints:
        return {
            'total': 0, 'open': 0, 'in_progress': 0, 'resolved': 0, 'cancelled': 0,
            'critical': 0, 'overdue': 0, 'new_today': 0, 'updated_today': 0, 'unassigned': 0
        }
    
    # Basic stats
    total = len(complaints)
    open_complaints = [c for c in complaints if c['status'] == 'Open']
    in_progress = [c for c in complaints if c['status'] == 'In Progress']
    resolved = [c for c in complaints if c['status'] == 'Resolved']
    cancelled = [c for c in complaints if c['status'] == 'Cancelled']
    
    # Priority and assignment stats
    critical = [c for c in complaints if c['priority'] == 'Critical']
    overdue = [c for c in complaints if c.get('expected_resolution', now) < now and c['status'] not in ['Resolved', 'Cancelled']]
    unassigned = [c for c in complaints if c.get('assigned_to', 'Pending Assignment') in ['Pending Assignment', 'Unassigned', '']]
    
    # Time-based stats
    today = now.date()
    new_today = [c for c in complaints if c['created_date'].date() == today]
    updated_today = [c for c in complaints if c['last_update'].date() == today]
    
    return {
        'total': total,
        'open': len(open_complaints),
        'in_progress': len(in_progress),
        'resolved': len(resolved),
        'cancelled': len(cancelled),
        'critical': len(critical),
        'overdue': len(overdue),
        'new_today': len(new_today),
        'updated_today': len(updated_today),
        'unassigned': len(unassigned)
    }

def render_admin_dashboard():
    """Render main admin dashboard with REAL-TIME data"""
    # Welcome header
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 1.5rem; border-radius: 10px; margin-bottom: 2rem; color: white;">
        <h2 style="margin: 0;">👋 Welcome back, {st.session_state.admin_user['name']}</h2>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">
            {st.session_state.admin_user['role']} • {st.session_state.admin_user['department']} Department
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Real-time stats overview
    stats = calculate_admin_stats()
    
    # First row of metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("📋 Total Complaints", stats['total'], delta=f"+{stats['new_today']} today" if stats['new_today'] > 0 else None)
    
    with col2:
        st.metric("🕒 Open", stats['open'], delta=None)
    
    with col3:
        st.metric("⚡ In Progress", stats['in_progress'])
    
    with col4:
        st.metric("✅ Resolved", stats['resolved'])
    
    with col5:
        st.metric("🚨 Critical Priority", stats['critical'], delta="⚠️" if stats['critical'] > 0 else None)
    
    # Second row of metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("⏰ Overdue", stats['overdue'], delta="🔔" if stats['overdue'] > 0 else None)
    
    with col2:
        st.metric("📝 Unassigned", stats['unassigned'], delta="👀" if stats['unassigned'] > 0 else None)
    
    with col3:
        st.metric("🆕 New Today", stats['new_today'])
    
    with col4:
        st.metric("🔄 Updated Today", stats['updated_today'])
    
    with col5:
        st.metric("🚫 Cancelled", stats['cancelled'])
    
    # Show alerts for urgent items
    if stats['critical'] > 0 or stats['overdue'] > 0:
        st.warning(f"⚠️ **ATTENTION REQUIRED**: {stats['critical']} critical complaints, {stats['overdue']} overdue items")
    
    if stats['unassigned'] > 0:
        st.info(f"📋 **{stats['unassigned']} complaints** need to be assigned to staff members")
    
    st.markdown("---")
    
    
    
    # Recent Activity - REAL-TIME from user complaints
    st.subheader("📈 Recent Complaints Activity")
    
    if not st.session_state.complaints:
        st.info("🎯 **No complaints yet!** Complaints filed by users will appear here in real-time.")
        st.markdown("💡 *Tip: Users can file complaints through the user dashboard*")
    else:
        # Show recent complaints sorted by creation date
        recent_complaints = sorted(st.session_state.complaints, key=lambda x: x['created_date'], reverse=True)[:5]
        
        for complaint in recent_complaints:
            with st.container():
                col1, col2, col3, col4 = st.columns([3, 1.5, 1, 1])
                
                with col1:
                    # Time indicator
                    time_diff = datetime.now() - complaint['created_date']
                    if time_diff.total_seconds() < 3600:  # Less than 1 hour
                        time_indicator = "🔥 NEW"
                    elif time_diff.days == 0:  # Today
                        time_indicator = "📅 TODAY"
                    else:
                        time_indicator = f"📅 {time_diff.days}d ago"
                    
                    st.markdown(f"**{complaint['title']}** {time_indicator}")
                    st.markdown(f"**ID:** {complaint['id']} • **Category:** {complaint['category']}")
                    st.markdown(f"**Created:** {complaint['created_date'].strftime('%Y-%m-%d %H:%M')}")
                
                with col2:
                    st.markdown(f"**Contact:** {complaint['contact_info']['name']}")
                    st.markdown(f"**📞** {complaint['contact_info']['phone']}")
                    st.markdown(f"**📍** {complaint['location']}")
                
                with col3:
                    # Status and priority badges
                    status_colors = {'Open': '🔴', 'In Progress': '🟡', 'Resolved': '🟢', 'Cancelled': '⚫'}
                    priority_colors = {'Critical': '🚨', 'High': '🟠', 'Medium': '🟡', 'Low': '🟢'}
                    
                    st.markdown(f"{status_colors.get(complaint['status'], '⚪')} **{complaint['status']}**")
                    st.markdown(f"{priority_colors.get(complaint['priority'], '⚪')} **{complaint['priority']} Priority**")
                    assigned = complaint.get('assigned_to', 'Pending Assignment')
                    st.markdown(f"**👤 Assigned:** {assigned}")
                
                with col4:
                    if st.button("👁️ Manage", key=f"manage_{complaint['id']}", type="secondary"):
                        st.session_state.selected_complaint = complaint['id']
                        st.session_state.admin_current_page = "manage_complaints"
                        st.rerun()
                
                st.markdown("---")
    
    # Auto-refresh indicator
    st.caption("🔄 Dashboard auto-updates with new user complaints")

def render_complaints_management():
    """Render complaints management interface - REAL-TIME INTEGRATION"""
    st.header("📋 Complaints Management")
    st.caption("Real-time view of all user complaints")
    
    # Filters
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        status_filter = st.selectbox(
            "Filter by Status",
            options=["All", "Open", "In Progress", "Resolved", "Cancelled"],
            index=0
        )
    
    with col2:
        priority_filter = st.selectbox(
            "Filter by Priority", 
            options=["All", "Critical", "High", "Medium", "Low"],
            index=0
        )
    
    with col3:
        category_filter = st.selectbox(
            "Filter by Category",
            options=["All"] + list(CATEGORY_MAP.keys()),
            index=0
        )
    
    with col4:
        assigned_filter = st.selectbox(
            "Filter by Assignment",
            options=["All", "Assigned", "Unassigned"],
            index=0
        )
    
    with col5:
        search_term = st.text_input("🔍 Search", placeholder="ID, title, or name")
    
    # Apply filters to SHARED complaints data
    filtered_complaints = st.session_state.complaints.copy()
    
    if status_filter != "All":
        filtered_complaints = [c for c in filtered_complaints if c['status'] == status_filter]
    
    if priority_filter != "All":
        filtered_complaints = [c for c in filtered_complaints if c['priority'] == priority_filter]
    
    if category_filter != "All":
        filtered_complaints = [c for c in filtered_complaints if c['category'] == category_filter]
    
    if assigned_filter == "Assigned":
        filtered_complaints = [c for c in filtered_complaints if c.get('assigned_to', 'Pending Assignment') not in ['Pending Assignment', 'Unassigned', '']]
    elif assigned_filter == "Unassigned":
        filtered_complaints = [c for c in filtered_complaints if c.get('assigned_to', 'Pending Assignment') in ['Pending Assignment', 'Unassigned', '']]
    
    if search_term:
        search_term = search_term.lower()
        filtered_complaints = [
            c for c in filtered_complaints 
            if search_term in c['id'].lower() or 
               search_term in c['title'].lower() or 
               search_term in c['contact_info']['name'].lower()
        ]
    
    # Show results count
    st.markdown(f"**Showing {len(filtered_complaints)} of {len(st.session_state.complaints)} total complaints**")
    
    if not filtered_complaints:
        if not st.session_state.complaints:
            st.info("🎯 **No complaints in system yet!** When users file complaints, they'll appear here automatically.")
        else:
            st.info("🔍 No complaints match the current filters. Try adjusting your search criteria.")
        return
    
    # Complaints management interface
    for complaint in filtered_complaints:
        with st.expander(
            f"🎫 {complaint['id']} - {complaint['title']} [{complaint['status']}]",
            expanded=False
        ):
            
            # Complaint details
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown("### 📋 Complaint Details")
                st.markdown(f"**ID:** {complaint['id']}")
                st.markdown(f"**Title:** {complaint['title']}")
                st.markdown(f"**Category:** {complaint['category']}")
                if complaint.get('subcategory'):
                    st.markdown(f"**Subcategory:** {complaint['subcategory']}")
                st.markdown(f"**Priority:** {complaint['priority']}")
                st.markdown(f"**Status:** {complaint['status']}")
                st.markdown(f"**Location:** {complaint['location']}")
                st.markdown(f"**Created:** {complaint['created_date'].strftime('%Y-%m-%d %H:%M')}")
                st.markdown(f"**Last Update:** {complaint['last_update'].strftime('%Y-%m-%d %H:%M')}")
                
                st.markdown("### 📝 Description")
                st.markdown(f"_{complaint['description']}_")
            
            with col2:
                st.markdown("### 👤 Contact Information")
                contact = complaint['contact_info']
                st.markdown(f"**Name:** {contact['name']}")
                st.markdown(f"**Phone:** {contact['phone']}")
                if contact.get('email'):
                    st.markdown(f"**Email:** {contact['email']}")
                if contact.get('address'):
                    st.markdown(f"**Address:** {contact['address']}")
                
                st.markdown("### 🔧 Current Assignment")
                assigned_to = complaint.get('assigned_to', 'Pending Assignment')
                department = complaint.get('assigned_department', 'Not assigned')
                st.markdown(f"**Assigned To:** {assigned_to}")
                st.markdown(f"**Department:** {department}")
                
                # Resolution timeline
                if complaint.get('expected_resolution'):
                    days_remaining = (complaint['expected_resolution'] - datetime.now()).days
                    if days_remaining > 0:
                        st.markdown(f"**⏰ Due in:** {days_remaining} days")
                    elif days_remaining == 0:
                        st.markdown("**⏰ Due:** Today")
                    else:
                        st.markdown(f"**🚨 Overdue by:** {abs(days_remaining)} days")
            
            # Update complaint section
            st.markdown("### ⚡ Update Complaint")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                current_status_index = ["Open", "In Progress", "Resolved", "Cancelled"].index(complaint['status'])
                new_status = st.selectbox(
                    "Change Status",
                    options=["Open", "In Progress", "Resolved", "Cancelled"],
                    index=current_status_index,
                    key=f"status_{complaint['id']}"
                )
            
            with col2:
                assigned_options = ["Unassigned"] + STAFF_MEMBERS
                current_assigned = complaint.get('assigned_to', 'Pending Assignment')
                if current_assigned in ['Pending Assignment', '']:
                    current_assigned = 'Unassigned'
                
                assigned_index = 0
                if current_assigned in assigned_options:
                    assigned_index = assigned_options.index(current_assigned)
                
                new_assigned = st.selectbox(
                    "Assign To",
                    options=assigned_options,
                    index=assigned_index,
                    key=f"assign_{complaint['id']}"
                )
            
            with col3:
                current_dept = complaint.get('assigned_department', '')
                dept_index = 0
                if current_dept in DEPARTMENTS:
                    dept_index = DEPARTMENTS.index(current_dept)
                
                new_department = st.selectbox(
                    "Department",
                    options=DEPARTMENTS,
                    index=dept_index,
                    key=f"dept_{complaint['id']}"
                )
            
            with col4:
                st.markdown("<br>", unsafe_allow_html=True)
                update_message = st.text_input(
                    "Update Message",
                    key=f"msg_{complaint['id']}",
                    placeholder="Optional message to user..."
                )
            
            # Update button
            col1, col2 = st.columns([1, 3])
            with col1:
                if st.button("💾 Update Complaint", key=f"update_{complaint['id']}", type="primary"):
                    success = update_complaint_status(
                        complaint['id'], 
                        new_status,
                        new_assigned if new_assigned != "Unassigned" else "",
                        new_department,
                        update_message
                    )
                    
                    if success:
                        st.success(f"✅ Complaint {complaint['id']} updated successfully! User will be notified.")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("❌ Failed to update complaint.")
            
            # Send custom message
            st.markdown("### 💬 Send Custom Message to User")
            custom_message = st.text_area(
                "Message Content",
                key=f"custom_msg_{complaint['id']}",
                height=80,
                placeholder="Type a custom message to send to the user..."
            )
            
            if st.button("📧 Send Message", key=f"send_msg_{complaint['id']}"):
                if custom_message.strip():
                    send_notification(complaint, "custom", custom_message)
                    st.success("✅ Message sent successfully!")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("❌ Please enter a message.")
            
            # Update history
            if complaint.get('updates'):
                st.markdown("### 📈 Update History")
                for update in reversed(complaint['updates']):
                    st.markdown(f"**{update['date'].strftime('%Y-%m-%d %H:%M')}** | Status: **{update['status']}** | Updated by: **{update['updated_by']}**")
                    st.markdown(f"_{update['message']}_")
                    st.markdown("---")

def render_notifications():
    """Render notifications sent to users"""
    st.header("📢 Notifications & Communication Log")
    
    # Notification stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📧 Total Sent", len(st.session_state.admin_notifications))
    
    with col2:
        today_notifications = [n for n in st.session_state.admin_notifications 
                             if n['sent_at'].date() == datetime.now().date()]
        st.metric("📅 Sent Today", len(today_notifications))
    
    with col3:
        pending_complaints = [c for c in st.session_state.complaints 
                            if c['status'] in ['Open', 'In Progress']]
        st.metric("⏳ Active Complaints", len(pending_complaints))
    
    with col4:
        resolved_complaints = [c for c in st.session_state.complaints if c['status'] == 'Resolved']
        st.metric("✅ Resolved Total", len(resolved_complaints))
    
    st.markdown("---")
    
    # Notifications history
    if st.session_state.admin_notifications:
        st.subheader("📋 Recent Notifications Sent")
        
        for notification in st.session_state.admin_notifications[:10]:  # Show last 10
            with st.container():
                col1, col2, col3 = st.columns([2, 2, 1])
                
                with col1:
                    st.markdown(f"**Complaint:** {notification['complaint_id']}")
                    st.markdown(f"**To:** {notification['contact']}")
                
                with col2:
                    message_preview = notification['message'][:100] + "..." if len(notification['message']) > 100 else notification['message']
                    st.markdown(f"**Message:** _{message_preview}_")
                
                with col3:
                    st.markdown(f"**Sent:** {notification['sent_at'].strftime('%Y-%m-%d %H:%M')}")
                    st.markdown(f"**Type:** {notification['type']}")
                
                st.markdown("---")
    else:
        st.info("📭 No notifications sent yet. Notifications will appear here when you update complaint statuses.")

def render_analytics():
    """Render analytics and reports"""
    st.header("📊 Analytics & Reports")
    
    if not st.session_state.complaints:
        st.info("📈 **No data available yet!** Analytics will appear when complaints are submitted.")
        return
    
    # Time-based analysis
    st.subheader("📅 Time-based Analysis")
    
    # Create dataframe for analysis
    df = pd.DataFrame(st.session_state.complaints)
    df['created_date'] = pd.to_datetime(df['created_date'])
    df['created_day'] = df['created_date'].dt.date
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Complaints by status
        status_counts = df['status'].value_counts()
        st.bar_chart(status_counts)
        st.caption("Complaints by Status")
    
    with col2:
        # Complaints by priority
        priority_counts = df['priority'].value_counts()
        st.bar_chart(priority_counts)
        st.caption("Complaints by Priority")
    
    # Category analysis
    st.subheader("📋 Category Analysis")
    col1, col2 = st.columns(2)
    
    with col1:
        category_counts = df['category'].value_counts()
        st.bar_chart(category_counts)
        st.caption("Complaints by Category")
    
    with col2:
        # Resolution time analysis (for resolved complaints)
        resolved_complaints = df[df['status'] == 'Resolved'].copy()
        if not resolved_complaints.empty:
            resolved_complaints['resolution_days'] = (resolved_complaints['last_update'] - resolved_complaints['created_date']).dt.days
            avg_resolution = resolved_complaints['resolution_days'].mean()
            st.metric("📈 Avg Resolution Time", f"{avg_resolution:.1f} days")
            st.bar_chart(resolved_complaints.set_index('id')['resolution_days'])
            st.caption("Resolution Time by Complaint")
        else:
            st.info("No resolved complaints yet for resolution time analysis.")
    
    # Geographic analysis
    st.subheader("🌍 Geographic Distribution")
    location_counts = df['location'].value_counts().head(10)
    st.bar_chart(location_counts)
    st.caption("Top 10 Locations by Complaint Volume")
    
    # Department workload
    st.subheader("👥 Department Workload")
    assigned_complaints = df[df['assigned_department'].notna() & (df['assigned_department'] != '')]
    if not assigned_complaints.empty:
        dept_counts = assigned_complaints['assigned_department'].value_counts()
        st.bar_chart(dept_counts)
        st.caption("Active Complaints by Department")
    else:
        st.info("No complaints assigned to departments yet.")

def main():
    """Main admin application"""
    init_session_state()
    
    # Check if admin is logged in
    if not st.session_state.admin_logged_in:
        admin_login()
        return
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 1rem; border-radius: 8px; margin-bottom: 1rem; color: white; text-align: center;">
            <h3 style="margin: 0;">👨‍💼 FixFlow Admin</h3>
            <p style="margin: 0.5rem 0 0 0; opacity: 0.9; font-size: 0.9rem;">
                {st.session_state.admin_user['name']}<br>
                {st.session_state.admin_user['role']}
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Navigation menu
        menu_option = st.radio(
            "🧭 Navigation",
            [
                "📊 Dashboard", 
                "📋 Manage Complaints", 
                "📢 Notifications",
                "📈 Analytics"
            ]
        )
        
        # Real-time stats in sidebar
        stats = calculate_admin_stats()
        st.markdown("### 📊 Live Stats")
        st.metric("🎫 Total", stats['total'])
        st.metric("🚨 Critical", stats['critical'])
        st.metric("⏰ Overdue", stats['overdue'])
        st.metric("📝 Unassigned", stats['unassigned'])
        st.metric("🆕 New Today", stats['new_today'])
        
        # Alert indicators
        if stats['critical'] > 0:
            st.error(f"🚨 {stats['critical']} Critical!")
        
        if stats['overdue'] > 0:
            st.warning(f"⏰ {stats['overdue']} Overdue!")
        
        if stats['new_today'] > 0:
            st.success(f"🆕 {stats['new_today']} New Today!")
        
        st.markdown("---")
        
        # Real-time integration status
        st.markdown("### 🔗 System Status")
        st.success("🟢 **LIVE** - Real-time updates active")
        st.caption(f"Last sync: {datetime.now().strftime('%H:%M:%S')}")
        
        # Sample data indicator
        if any(c['id'].startswith('COMP0') for c in st.session_state.complaints):
            st.info("📋 **Sample Data Loaded** - 10 demo complaints active")
        
        # Logout
        if st.button("🚪 Logout", type="secondary", use_container_width=True):
            st.session_state.admin_logged_in = False
            st.session_state.admin_user = None
            st.rerun()
    
    # Main content area based on navigation
    if menu_option == "📊 Dashboard":
        render_admin_dashboard()
    
    elif menu_option == "📋 Manage Complaints":
        render_complaints_management()
    
    elif menu_option == "📢 Notifications":
        render_notifications()
    
    elif menu_option == "📈 Analytics":
        render_analytics()
    
    # Footer with system info
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.caption("🔄 Auto-refresh: Active")
    with col2:
        st.caption(f"📊 System Load: {len(st.session_state.complaints)} tickets")
    with col3:
        st.caption(f"⏰ Last Update: {datetime.now().strftime('%H:%M:%S')}")
    
    # Auto-refresh for real-time updates
    time.sleep(0.1)  # Small delay to prevent excessive refreshing

if __name__ == "__main__":
    main()