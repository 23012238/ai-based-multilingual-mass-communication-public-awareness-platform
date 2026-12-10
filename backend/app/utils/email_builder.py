import re
from backend.app.config.settings import settings
from backend.app.utils.tracking import generate_open_token, generate_click_token, generate_feedback_token, generate_interest_token

def generate_subject(campaign_name: str) -> str:
    """
    Generate a dynamic, professional subject based on the campaign name.
    """
    if not campaign_name:
        return "Important Public Awareness Message"
    
    # Clean up the name (e.g. "health awareness" -> "Health Awareness")
    clean_name = campaign_name.strip().title()
    return f"{clean_name} \u2013 Important Public Awareness Message"

def _inject_click_tracking(content: str, delivery_id: str) -> str:
    """
    Finds URLs in the HTML and replaces them with click tracking links.
    """
    def replace_link(match):
        original_url = match.group(1)
        # Skip if it's already a tracking URL
        if f"{settings.API_V1_STR}/tracking" in original_url:
            return match.group(0)
        click_token = generate_click_token(str(delivery_id), original_url)
        # Assuming frontend handles /api/v1 routing to backend in production, or fallback to backend URL
        tracking_url = f"{settings.BACKEND_URL.rstrip('/')}{settings.API_V1_STR}/tracking/click/{click_token}"
        return f'href="{tracking_url}"'
        
    return re.sub(r'href=[\'"](https?://[^\'"]+)[\'"]', replace_link, content)

def build_html_email(campaign_name: str, raw_content: str, delivery_id: str) -> str:
    """
    Wraps the raw content in a professional HTML email layout.
    Injects open pixel, click tracking, and feedback forms.
    """
    fb_token = generate_feedback_token(str(delivery_id))
    frontend_url = settings.FRONTEND_URL.rstrip('/')
    backend_url = settings.BACKEND_URL.rstrip('/')
    
    # Ensure paragraphs are formatted if it's plain text
    formatted_content = raw_content
    if "<html" not in formatted_content.lower() and "<p" not in formatted_content.lower():
        # Replace newlines with <br> for plain text inputs
        formatted_content = f"<p>{formatted_content.replace(chr(10), '<br>')}</p>"
        
    # Inject click tracking
    tracked_content = _inject_click_tracking(formatted_content, delivery_id)
    
    # Open tracking pixel
    open_token = generate_open_token(str(delivery_id))
    pixel_url = f"{backend_url}{settings.API_V1_STR}/tracking/open/{open_token}"
    pixel_tag = f'<img src="{pixel_url}" width="1" height="1" style="display:none;" alt="" />'
    
    c_name = campaign_name if campaign_name else "Important Notification"
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{c_name}</title>
</head>
<body style="margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7f6; color: #333333;">
    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: #f4f7f6; padding: 20px;">
        <tr>
            <td align="center">
                <table width="100%" max-width="600" cellpadding="0" cellspacing="0" border="0" style="background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.05); max-width: 600px; margin: 0 auto;">
                    
                    <!-- Header -->
                    <tr>
                        <td style="background-color: #2563eb; padding: 30px 20px; text-align: center;">
                            <h1 style="color: #ffffff; margin: 0; font-size: 24px; font-weight: 600; text-transform: uppercase; letter-spacing: 1px;">{c_name}</h1>
                            <p style="color: #bfdbfe; margin: 10px 0 0 0; font-size: 14px;">Important Wellness & Public Awareness Information</p>
                        </td>
                    </tr>
                    
                    <!-- Main Content -->
                    <tr>
                        <td style="padding: 40px 30px; font-size: 16px; line-height: 1.6; color: #475569;">
                            {tracked_content}
                        </td>
                    </tr>
                    
                    <!-- Interest Section -->
                    <tr>
                        <td style="padding: 20px 30px; background-color: #ffffff; text-align: center; border-top: 1px solid #e2e8f0;">
                            <p style="color: #475569; font-size: 16px; margin-bottom: 20px;">Are you interested in receiving more information about this campaign?</p>
                            <div style="margin-bottom: 10px;">
                                <a href="{backend_url}/api/v1/engagement/interest?token={generate_interest_token(str(delivery_id), True)}" style="display: inline-block; padding: 12px 24px; margin: 0 10px 10px 10px; background-color: #2563eb; color: #ffffff; text-decoration: none; border-radius: 6px; font-weight: bold; font-size: 15px;">👍 Interested</a>
                                <a href="{backend_url}/api/v1/engagement/not-interested?token={generate_interest_token(str(delivery_id), False)}" style="display: inline-block; padding: 12px 24px; margin: 0 10px 10px 10px; background-color: #f1f5f9; color: #475569; text-decoration: none; border-radius: 6px; font-weight: bold; font-size: 15px; border: 1px solid #cbd5e1;">👎 Not Interested</a>
                            </div>
                        </td>
                    </tr>
                    
                    <!-- Feedback Section -->
                    <tr>
                        <td style="padding: 30px; background-color: #f8fafc; border-top: 1px solid #e2e8f0; text-align: center;">
                            <h3 style="margin-top: 0; color: #1e293b; font-size: 18px; font-weight: 600;">We value your feedback</h3>
                            <p style="color: #64748b; font-size: 14px; margin-bottom: 20px;">How was this message?</p>
                            
                            <div style="margin-bottom: 25px;">
                                <a href="{backend_url}/api/v1/engagement/feedback/{fb_token}?sentiment=positive" style="display: inline-block; padding: 12px 20px; margin: 0 5px 10px 5px; background-color: #10b981; color: #ffffff; text-decoration: none; border-radius: 6px; font-weight: bold; font-size: 14px;">Positive</a>
                                <a href="{backend_url}/api/v1/engagement/feedback/{fb_token}?sentiment=neutral" style="display: inline-block; padding: 12px 20px; margin: 0 5px 10px 5px; background-color: #64748b; color: #ffffff; text-decoration: none; border-radius: 6px; font-weight: bold; font-size: 14px;">Neutral</a>
                                <a href="{backend_url}/api/v1/engagement/feedback/{fb_token}?sentiment=negative" style="display: inline-block; padding: 12px 20px; margin: 0 5px 10px 5px; background-color: #ef4444; color: #ffffff; text-decoration: none; border-radius: 6px; font-weight: bold; font-size: 14px;">Negative</a>
                            </div>
                            
                            <p style="color: #64748b; font-size: 14px; margin-bottom: 15px;">Want to tell us more?</p>
                            <a href="{frontend_url}/feedback?token={fb_token}" style="display: inline-block; padding: 10px 24px; border: 2px solid #38bdf8; color: #0284c7; text-decoration: none; border-radius: 6px; font-weight: bold; font-size: 14px; background-color: transparent;">Give Feedback</a>
                        </td>
                    </tr>
                    
                    <!-- Footer with Pixel -->
                    <tr>
                        <td style="padding: 20px; background-color: #1e293b; text-align: center;">
                            <p style="color: #94a3b8; font-size: 12px; margin: 0;">This is an automated public awareness message. Please do not reply directly to this email.</p>
                            {pixel_tag}
                        </td>
                    </tr>
                    
                </table>
            </td>
        </tr>
    </table>
</body>
</html>"""
    return html

def build_text_email(campaign_name: str, raw_content: str, delivery_id: str) -> str:
    """
    Builds a plain-text fallback version of the email, preserving readability and links.
    """
    fb_token = generate_feedback_token(str(delivery_id))
    frontend_url = settings.FRONTEND_URL.rstrip('/')
    backend_url = settings.BACKEND_URL.rstrip('/')
    
    # Simple HTML tag stripper (if raw_content contains basic HTML)
    text_content = re.sub(r'<br\s*/?>', '\n', raw_content, flags=re.IGNORECASE)
    text_content = re.sub(r'</p>', '\n\n', text_content, flags=re.IGNORECASE)
    text_content = re.sub(r'<[^>]+>', '', text_content)
    text_content = text_content.strip()
    
    # Decode basic entities
    text_content = text_content.replace('&nbsp;', ' ').replace('&amp;', '&')

    c_name = campaign_name.upper() if campaign_name else "IMPORTANT NOTIFICATION"
    text = f"""{c_name}
---
Important Wellness & Public Awareness Information

{text_content}

---
Are you interested in receiving more information about this campaign?
👍 Interested: {backend_url}/api/v1/engagement/interest?token={generate_interest_token(str(delivery_id), True)}
👎 Not Interested: {backend_url}/api/v1/engagement/not-interested?token={generate_interest_token(str(delivery_id), False)}

---
WE VALUE YOUR FEEDBACK
How was this message? Let us know:

Positive: {backend_url}/api/v1/engagement/feedback/{fb_token}?sentiment=positive
Neutral:  {backend_url}/api/v1/engagement/feedback/{fb_token}?sentiment=neutral
Negative: {backend_url}/api/v1/engagement/feedback/{fb_token}?sentiment=negative

Want to tell us more? 
Give Feedback: {frontend_url}/feedback?token={fb_token}

---
This is an automated public awareness message. Please do not reply directly to this email.
"""
    return text
