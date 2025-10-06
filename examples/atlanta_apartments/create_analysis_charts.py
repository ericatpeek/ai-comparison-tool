#!/usr/bin/env python3
"""
Create simple text-based visualizations for the analysis
"""

def create_bar_chart(data, title, max_width=50):
    """Create a simple text-based bar chart."""
    print(f"\n{title}")
    print("=" * (max_width + 30))

    max_value = max(value for _, value in data)

    for label, value in data:
        bar_length = int((value / max_value) * max_width)
        bar = "█" * bar_length
        print(f"{label:30s} {bar} {value}")
    print()

def main():
    print("\n" + "=" * 80)
    print("ATLANTA APARTMENTS ANALYSIS - VISUAL SUMMARY")
    print("=" * 80)

    # Top apartments
    top_apartments = [
        ("The Mitchell", 10),
        ("The Mix Apartments", 4),
        ("Westmar Student Lofts", 4),
        ("The Rocca Piazza", 3),
        ("Roosevelt School", 3),
        ("Roosevelt School Apts", 3),
        ("Park Central Atlanta", 3),
        ("47 other communities", 94),
        ("35 single mentions", 35),
    ]

    create_bar_chart(top_apartments, "TOP APARTMENT COMMUNITIES BY MENTIONS")

    # Top sources
    top_sources = [
        ("reddit.com", 300),
        ("apartmentlist.com", 184),
        ("zillow.com", 96),
        ("apartments.com", 81),
        ("apartmentguide.com", 76),
        ("zumper.com", 76),
        ("apartmentfinder.com", 72),
        ("aptamigo.com", 65),
        ("rentcafe.com", 64),
        ("axios.com", 64),
        ("offcampushousing.emory.edu", 64),
        ("hereatlanta.com", 60),
        ("redfin.com", 56),
        ("Other 124 sources", 1401),
    ]

    create_bar_chart(top_sources, "TOP SOURCES BY CITATION COUNT", max_width=60)

    # Source categories
    source_categories = [
        ("Reddit/Social", 300),
        ("Rental Aggregators", 661),
        ("Local Atlanta Media", 204),
        ("University Housing", 92),
        ("Real Estate Platforms", 113),
        ("Property Websites", 60),
        ("Other", 929),
    ]

    create_bar_chart(source_categories, "SOURCE CITATIONS BY CATEGORY", max_width=50)

    # Distribution insights
    print("\nDISTRIBUTION ANALYSIS")
    print("=" * 80)
    print(f"\nAPARTMENT MENTIONS DISTRIBUTION:")
    print(f"  • Single mention (1):        35 communities (42.7%)")
    print(f"  • Low mentions (2):          46 communities (56.1%)")
    print(f"  • Medium mentions (3-4):      6 communities (7.3%)")
    print(f"  • High mentions (5+):         1 community  (1.2%) <- The Mitchell")
    print(f"\nSOURCE CITATION DISTRIBUTION:")
    print(f"  • Rare usage (1-9):           1 source     (0.7%)")
    print(f"  • Moderate usage (10-49):    95 sources   (69.3%)")
    print(f"  • Frequent usage (50+):      41 sources   (29.9%)")
    print(f"  • Heavy usage (100+):         2 sources    (1.5%) <- Reddit, ApartmentList")

    # Key findings
    print("\n" + "=" * 80)
    print("KEY FINDINGS SUMMARY")
    print("=" * 80)
    print("""
1. THE MITCHELL DOMINATES RECOMMENDATIONS
   • 10 mentions = 6.9% of all apartment mentions
   • 2.5x more than next most-mentioned properties
   • Top sources: apartmentlist.com (68), apartmentguide.com (48), hereatlanta.com (44)

2. REDDIT IS THE PRIMARY INFORMATION SOURCE
   • 300 citations = 12.7% of all source citations
   • 63% more citations than #2 source (apartmentlist.com with 184)
   • Appears across all query types and recommendations

3. RENTAL AGGREGATORS FORM CORE DATASET
   • Top 8 rental platforms: 661 citations (28% of total)
   • Dominated by: apartmentlist.com, zillow.com, apartments.com
   • Traditional listing sites heavily relied upon

4. STUDENT HOUSING FORMS DISTINCT CLUSTER
   • Westmar Student Lofts, The Mix Apartments show identical source patterns
   • Strong Reddit presence + university housing portals
   • ChatGPT successfully segments student-focused properties

5. LONG TAIL DISTRIBUTION
   • 42.7% of communities mentioned only once
   • 56.1% mentioned twice
   • Only 1.2% (The Mitchell) mentioned 5+ times
   • High diversity but clear leader

6. SOURCE CONSISTENCY
   • All 137 sources cited multiple times (no one-off citations)
   • 41 sources (30%) have 10+ citations
   • ChatGPT relies on established, consistent sources
    """)

    print("\n" + "=" * 80)
    print("RECOMMENDATIONS")
    print("=" * 80)
    print("""
FOR APARTMENT SEEKERS:
  ✓ Independently verify The Mitchell (unusually high mention rate)
  ✓ Cross-reference Reddit recommendations with professional sources
  ✓ Consider underrepresented neighborhoods for better value
  ✓ Validate source recency (ensure 2025 market data)

FOR RESEARCHERS:
  ✓ Investigate The Mitchell's digital footprint (SEO, Reddit presence)
  ✓ Analyze Reddit thread dates for currency
  ✓ Compare recommendations vs. actual rental market data
  ✓ Track how recommendations evolve with model updates

FOR AI EVALUATION:
  ✓ Assess 12.7% Reddit reliance - appropriate level?
  ✓ Validate source recency for Q4 2025 Atlanta market
  ✓ Analyze geographic coverage gaps (Downtown, Westside underrepresented)
  ✓ Investigate bias causing The Mitchell's 2.5x dominance
    """)

    print("\n" + "=" * 80)
    print("FILES GENERATED")
    print("=" * 80)
    print("""
REPORTS:
  • atlanta_apartments_analysis_report.md  (Comprehensive analysis)
  • ANALYSIS_SUMMARY.md                    (Executive summary)

SCRIPTS:
  • analyze_apartments.py                  (Main analysis engine)
  • analyze_top_community_sources.py       (Correlation analysis)
  • create_analysis_charts.py              (This visualization script)

DATA:
  • atlanta_apartments_complete.csv        (Source data: 40 queries, 2,455 rows)
    """)

    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80 + "\n")

if __name__ == '__main__':
    main()
