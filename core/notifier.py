"""
Desktop notifications. Tries plyer first (cross-platform, works on macOS
and will work on Windows later without code changes). Falls back to a
plain console print if plyer isn't installed or notifications fail --
so the pipeline never crashes just because notifications didn't fire.
"""
from core.models import Opportunity

try:
    from plyer import notification as plyer_notification
    PLYER_AVAILABLE = True
except ImportError:
    PLYER_AVAILABLE = False


def notify_new_opportunity(opportunity: Opportunity) -> None:
    title = f"New: {opportunity.source.title()}"
    message = f"{opportunity.title}\n{opportunity.organizer}"

    if PLYER_AVAILABLE:
        try:
            plyer_notification.notify(
                title=title,
                message=message,
                app_name="Opportunity Radar",
                timeout=10,
            )
            return
        except Exception as e:
            print(f"[notifier] plyer failed ({e}), falling back to console")

    print(f"\n🔔 {title}\n   {opportunity.title}\n   {opportunity.organizer}\n   {opportunity.link}\n")
