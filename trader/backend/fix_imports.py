"""
Script to fix imports in API routes - run this once to update all routes.
"""
import re
from pathlib import Path

# Update statistics.py
stats_file = Path("backend/api/statistics.py")
if stats_file.exists():
    content = stats_file.read_text()
    content = content.replace(
        "from backend.services.stats_service import StatsService",
        "from backend.services_context import get_stats_service"
    )
    content = re.sub(
        r"stats_service: StatsService = None\)",
        ")",
        content
    )
    content = re.sub(
        r'"""Get Average True Range."""\s+if stats_service is None:',
        '"""Get Average True Range."""\n    stats_service = get_stats_service()\n    if stats_service is None:',
        content
    )
    content = re.sub(
        r'"""Get volatility."""\s+if stats_service is None:',
        '"""Get volatility."""\n    stats_service = get_stats_service()\n    if stats_service is None:',
        content
    )
    content = re.sub(
        r'"""Get Z-score."""\s+if stats_service is None:',
        '"""Get Z-score."""\n    stats_service = get_stats_service()\n    if stats_service is None:',
        content
    )
    content = re.sub(
        r'"""Get residuals."""\s+if stats_service is None:',
        '"""Get residuals."""\n    stats_service = get_stats_service()\n    if stats_service is None:',
        content
    )
    content = re.sub(
        r'"""Get mean reversion score."""\s+if stats_service is None:',
        '"""Get mean reversion score."""\n    stats_service = get_stats_service()\n    if stats_service is None:',
        content
    )
    content = re.sub(
        r'"""Get all statistics."""\s+if stats_service is None:',
        '"""Get all statistics."""\n    stats_service = get_stats_service()\n    if stats_service is None:',
        content
    )
    stats_file.write_text(content)

print("Updated statistics.py")

