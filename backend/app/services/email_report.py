import aiosmtplib
from email.message import EmailMessage
from jinja2 import Template
from app.config import settings
import logging

logger = logging.getLogger(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin:0;padding:0;background-color:#FAFAF7;font-family:system-ui,-apple-system,sans-serif;">
    <div style="max-width:600px;margin:0 auto;padding:32px 24px;">
        <div style="text-align:center;margin-bottom:32px;">
            <h1 style="color:#0D7C5F;font-size:24px;margin:0 0 4px;">Weekly Nutrition Report</h1>
            <p style="color:#6B7280;font-size:14px;margin:0;">{{ start_date }} – {{ end_date }}</p>
        </div>

        <div style="background:#fff;border-radius:12px;padding:24px;margin-bottom:16px;box-shadow:0 2px 8px rgba(0,0,0,0.06);">
            <table width="100%" cellpadding="0" cellspacing="0" style="margin-bottom:20px;">
                <tr>
                    <td style="text-align:center;padding:12px;">
                        <div style="font-size:32px;font-weight:700;color:#1A1A1A;">{{ avg_calories|round|int }}</div>
                        <div style="font-size:12px;color:#6B7280;margin-top:4px;">kcal/day avg</div>
                        <div style="font-size:12px;color:#0D7C5F;margin-top:2px;">target: {{ calorie_target }} kcal</div>
                    </td>
                    <td style="text-align:center;padding:12px;">
                        <div style="font-size:32px;font-weight:700;color:#1A1A1A;">{{ avg_protein|round(1) }}</div>
                        <div style="font-size:12px;color:#6B7280;margin-top:4px;">g protein/day avg</div>
                        <div style="font-size:12px;color:#E07C3E;margin-top:2px;">target: {{ protein_target }}g</div>
                    </td>
                </tr>
            </table>
        </div>

        <div style="background:#fff;border-radius:12px;padding:24px;margin-bottom:16px;box-shadow:0 2px 8px rgba(0,0,0,0.06);">
            <h2 style="font-size:16px;color:#1A1A1A;margin:0 0 16px;">Week Overview</h2>
            <table width="100%" cellpadding="8" cellspacing="0" style="font-size:14px;">
                <tr style="border-bottom:1px solid #F0F0EC;">
                    <td style="color:#6B7280;">Days tracked</td>
                    <td style="text-align:right;font-weight:600;">{{ days_tracked }} / 7</td>
                </tr>
                <tr style="border-bottom:1px solid #F0F0EC;">
                    <td style="color:#6B7280;">Meals logged</td>
                    <td style="text-align:right;font-weight:600;">{{ meals_logged }}</td>
                </tr>
                <tr style="border-bottom:1px solid #F0F0EC;">
                    <td style="color:#6B7280;">Total calories</td>
                    <td style="text-align:right;font-weight:600;">{{ total_calories|round|int }} kcal</td>
                </tr>
                <tr style="border-bottom:1px solid #F0F0EC;">
                    <td style="color:#6B7280;">Total protein</td>
                    <td style="text-align:right;font-weight:600;">{{ total_protein|round(1) }}g</td>
                </tr>
                <tr style="border-bottom:1px solid #F0F0EC;">
                    <td style="color:#6B7280;">Calorie target achievement</td>
                    <td style="text-align:right;font-weight:600;color:{{ '#0D7C5F' if calorie_achievement >= 80 else '#D97706' }};">{{ calorie_achievement }}%</td>
                </tr>
                <tr>
                    <td style="color:#6B7280;">Protein target achievement</td>
                    <td style="text-align:right;font-weight:600;color:{{ '#0D7C5F' if protein_achievement >= 80 else '#D97706' }};">{{ protein_achievement }}%</td>
                </tr>
            </table>
        </div>

        <div style="background:#fff;border-radius:12px;padding:24px;margin-bottom:16px;box-shadow:0 2px 8px rgba(0,0,0,0.06);">
            <h2 style="font-size:16px;color:#1A1A1A;margin:0 0 16px;">Notable Days</h2>
            <table width="100%" cellpadding="8" cellspacing="0" style="font-size:14px;">
                <tr style="border-bottom:1px solid #F0F0EC;">
                    <td style="color:#6B7280;">Highest calorie day</td>
                    <td style="text-align:right;font-weight:600;">{{ highest_calorie_day }}</td>
                </tr>
                <tr style="border-bottom:1px solid #F0F0EC;">
                    <td style="color:#6B7280;">Lowest calorie day</td>
                    <td style="text-align:right;font-weight:600;">{{ lowest_calorie_day }}</td>
                </tr>
                <tr>
                    <td style="color:#6B7280;">Best protein day</td>
                    <td style="text-align:right;font-weight:600;">{{ best_protein_day }}</td>
                </tr>
            </table>
        </div>

        {% if prev_week_comparison %}
        <div style="background:#fff;border-radius:12px;padding:24px;margin-bottom:16px;box-shadow:0 2px 8px rgba(0,0,0,0.06);">
            <h2 style="font-size:16px;color:#1A1A1A;margin:0 0 12px;">vs Previous Week</h2>
            <p style="font-size:14px;color:#6B7280;margin:0;">{{ prev_week_comparison }}</p>
        </div>
        {% endif %}

        <div style="background:#E8F5F0;border-radius:12px;padding:24px;margin-bottom:16px;">
            <h2 style="font-size:16px;color:#0D7C5F;margin:0 0 8px;">Summary</h2>
            <p style="font-size:14px;color:#1A1A1A;margin:0;line-height:1.6;">{{ summary }}</p>
        </div>

        <p style="text-align:center;font-size:12px;color:#9CA3AF;margin-top:32px;">
            FoodScanner · Your self-hosted nutrition tracker
        </p>
    </div>
</body>
</html>
"""


async def send_weekly_report(user_email: str, data: dict):
    if not settings.SMTP_HOST or settings.SMTP_HOST == "smtp.example.com":
        logger.info("SMTP not configured, skipping weekly report email")
        return

    template = Template(HTML_TEMPLATE)
    html_content = template.render(**data)

    message = EmailMessage()
    message["From"] = settings.SMTP_USERNAME or settings.REPORT_EMAIL
    message["To"] = user_email
    message["Subject"] = f"Weekly Nutrition Progress Report — {data.get('start_date', '')} to {data.get('end_date', '')}"
    message.set_content("Please enable HTML to view this report.")
    message.add_alternative(html_content, subtype="html")

    try:
        await aiosmtplib.send(
            message,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USERNAME,
            password=settings.SMTP_PASSWORD,
            use_tls=True,
        )
        logger.info(f"Weekly report sent to {user_email}")
    except Exception as e:
        logger.error(f"Failed to send weekly report to {user_email}: {e}")
