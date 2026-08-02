from typing import List, Dict
from datetime import datetime, timedelta
from ..core.models import SecurityFix, FixStatus, FixType


def generate_executive_report(fixes: List[SecurityFix], days: int = 7) -> Dict:
    """Generate executive summary report for last N days."""

    # Calculate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    # Filter fixes within date range
    recent_fixes = [
        f for f in fixes
        if datetime.fromisoformat(f.created_at) >= start_date
    ]

    # Count by type
    type_counts = {}
    for fix_type in FixType:
        type_counts[fix_type.value] = sum(1 for f in recent_fixes if f.fix_type == fix_type)

    # Count by status
    status_counts = {}
    for status in FixStatus:
        status_counts[status.value] = sum(1 for f in recent_fixes if f.status == status)

    # Calculate reliability rate (completed / total attempted)
    attempted = sum(1 for f in recent_fixes if f.status in [FixStatus.COMPLETED, FixStatus.FAILED])
    completed = sum(1 for f in recent_fixes if f.status == FixStatus.COMPLETED)
    reliability_rate = (completed / attempted * 100) if attempted > 0 else 0

    # Calculate expected hours saved (4 hours per completed fix)
    hours_per_fix = 4
    hours_saved = completed * hours_per_fix

    # Daily breakdown
    daily_breakdown = {}
    for day_offset in range(days):
        day_date = end_date - timedelta(days=day_offset)
        day_str = day_date.strftime("%Y-%m-%d")

        day_fixes = [
            f for f in recent_fixes
            if datetime.fromisoformat(f.created_at).date() == day_date.date()
        ]

        daily_breakdown[day_str] = {
            "total": len(day_fixes),
            "completed": sum(1 for f in day_fixes if f.status == FixStatus.COMPLETED),
            "failed": sum(1 for f in day_fixes if f.status == FixStatus.FAILED),
            "security": sum(1 for f in day_fixes if f.fix_type == FixType.SECURITY),
            "tech_debt": sum(1 for f in day_fixes if f.fix_type == FixType.TECH_DEBT),
        }

    return {
        "period_days": days,
        "period_start": start_date.isoformat(),
        "period_end": end_date.isoformat(),
        "total_fixes": len(recent_fixes),
        "type_breakdown": type_counts,
        "status_breakdown": status_counts,
        "reliability_rate": reliability_rate,
        "hours_saved": hours_saved,
        "daily_breakdown": daily_breakdown
    }


def print_executive_report(report: Dict):
    """Print executive report in a senior executive-friendly format."""
    print("\n" + "=" * 60)
    print("📊 EXECUTIVE SUMMARY")
    print("=" * 60)
    print(f"Period: Last {report['period_days']} days")
    print(f"Date Range: {report['period_start'][:10]} to {report['period_end'][:10]}")
    print()

    print("🎯 Overall Performance")
    print("-" * 60)
    print(f"Total Issues Addressed: {report['total_fixes']}")
    print(f"Reliability Rate: {report['reliability_rate']:.1f}%")
    print(f"⏱️  Expected Hours Saved: {report['hours_saved']} hours")
    print()

    print("📋 Issues by Type")
    print("-" * 60)
    for fix_type, count in report['type_breakdown'].items():
        if count > 0:
            emoji = {"security": "🔒", "tech_debt": "🧹", "bug": "🐛", "enhancement": "✨"}.get(fix_type, "📋")
            # Fix display name
            display_name = fix_type.replace("_", " ").title()
            print(f"  {emoji} {display_name}: {count}")
    print()

    print("📈 Status Breakdown")
    print("-" * 60)
    for status, count in report['status_breakdown'].items():
        if count > 0:
            emoji = {"completed": "✅", "failed": "❌", "pending": "⏳", "running": "🔄", "skipped": "⏭️"}.get(status, "❓")
            print(f"  {emoji} {status.title()}: {count}")
    print()

    print("📅 Daily Breakdown (Last 7 Days)")
    print("-" * 60)
    print(f"{'Date':<12} {'Total':<8} {'Completed':<10} {'Security':<10} {'Tech Debt':<12}")
    print("-" * 60)

    # Sort dates descending
    sorted_days = sorted(report['daily_breakdown'].keys(), reverse=True)
    for day in sorted_days:
        data = report['daily_breakdown'][day]
        print(f"{day:<12} {data['total']:<8} {data['completed']:<10} {data['security']:<10} {data['tech_debt']:<12}")

    print("=" * 60)


def generate_demo_historical_data() -> List[SecurityFix]:
    """Generate sample historical data for demo purposes."""
    import random
    from datetime import datetime, timedelta

    demo_fixes = []
    fix_types = [FixType.SECURITY, FixType.TECH_DEBT, FixType.BUG]
    statuses = [FixStatus.COMPLETED, FixStatus.COMPLETED, FixStatus.COMPLETED, FixStatus.FAILED]  # 75% success rate

    for day_offset in range(7, 0, -1):
        date = datetime.now() - timedelta(days=day_offset)

        # Generate 2-5 fixes per day
        num_fixes = random.randint(2, 5)

        for i in range(num_fixes):
            fix_type = random.choice(fix_types)
            status = random.choice(statuses)

            demo_fixes.append(SecurityFix(
                id=f"demo-{day_offset}-{i}",
                title=f"Demo {fix_type.value} fix #{i}",
                severity=random.choice(["CRITICAL", "HIGH", "MEDIUM"]),
                file_path="demo.txt",
                current_version="1.0",
                target_version="2.0",
                cve_id=f"CVE-2024-{random.randint(1000, 9999)}",
                fix_type=fix_type,
                status=status,
                devin_session_id=f"session-{day_offset}-{i}",
                pr_url=f"https://github.com/demo/pr/{day_offset}-{i}",
                created_at=date.isoformat(),
                completed_at=(date + timedelta(minutes=random.randint(2, 15))).isoformat() if status == FixStatus.COMPLETED else None
            ))

    return demo_fixes