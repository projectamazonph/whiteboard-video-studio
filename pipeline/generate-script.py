#!/usr/bin/env python3
"""
Script Generator for Whiteboard Training Videos.
Generates a structured JSON scene script from a topic description.
To be invoked by Hermes with LLM-generated content, or manually with a script.
"""

import argparse, json, os, sys
from datetime import datetime


# ── Functions for Hermes to use when generating scripts via LLM ──────────────

def create_script_structure(title, topic, scenes):
    """
    Create the full script JSON structure.
    
    Args:
        title: Video title
        topic: Topic description
        scenes: List of scene dicts with:
            - id: str (e.g., "scene-1")
            - scene_type: str (intro/concept/example/summary/outro)
            - narration: str (voiceover text)
            - duration_seconds: int
            - draw_order: list of visual element dicts
    """
    total_duration = sum(s.get("duration_seconds", 10) for s in scenes)
    
    return {
        "title": title,
        "topic": topic,
        "generated": datetime.utcnow().isoformat(),
        "total_duration_seconds": total_duration,
        "scenes": scenes
    }


def create_text_element(content, position="center", size=36, color="primary"):
    """Create a text visual element."""
    return {
        "type": "text",
        "content": content,
        "position": position,
        "size": size,
        "color": color
    }


def create_heading_element(content, position="top", size=48, color="primary"):
    """Create a heading visual element."""
    return {
        "type": "heading",
        "content": content,
        "position": position,
        "size": size,
        "color": color
    }


def create_icon_element(description, position="right", size=120, color="accent"):
    """Create an icon visual element."""
    return {
        "type": "icon",
        "description": description,
        "position": position,
        "size": size,
        "color": color
    }


def create_list_element(items, position="center", size=28, color="draw_ink"):
    """Create a bullet list visual element."""
    return {
        "type": "list",
        "items": items,
        "position": position,
        "size": size,
        "color": color
    }


# ── SCENE TEMPLATES ──────────────────────────────────────────────────────────

def intro_scene(title, subtitle=None, duration=25):
    """Create an intro scene with title."""
    elements = [
        create_heading_element(title, "center", 56, "primary"),
    ]
    if subtitle:
        elements.append(create_text_element(subtitle, "below_title", 32, "accent"))
    elements.append(create_icon_element("lightbulb", "right", 100))
    
    return {
        "id": "scene-intro",
        "scene_type": "intro",
        "narration": f"Welcome! In this lesson, we'll explore {title.lower()}. {subtitle or ''}",
        "duration_seconds": duration,
        "draw_order": elements
    }


def concept_scene(scene_id, heading, narration, bullet_points=None, icon="lightbulb", duration=40):
    """Create a concept explanation scene."""
    elements = [create_heading_element(heading, "top", 44, "primary")]
    if bullet_points:
        elements.append(create_list_element(bullet_points, "middle_left", 28, "draw_ink"))
    elements.append(create_icon_element(icon, "right", 100, "accent"))
    
    return {
        "id": scene_id,
        "scene_type": "concept",
        "narration": narration,
        "duration_seconds": duration,
        "draw_order": elements
    }


def example_scene(scene_id, heading, narration, example_text, icon="computer", duration=45):
    """Create an example/illustration scene."""
    elements = [
        create_heading_element(heading, "top", 44, "primary"),
        create_text_element(example_text, "center", 30, "draw_ink"),
        create_icon_element(icon, "top_right", 80, "accent")
    ]
    
    return {
        "id": scene_id,
        "scene_type": "example",
        "narration": narration,
        "duration_seconds": duration,
        "draw_order": elements
    }


def summary_scene(scene_id, heading, key_points, duration=30):
    """Create a summary/recap scene."""
    elements = [
        create_heading_element(heading, "top", 44, "primary"),
        create_list_element(key_points, "center", 30, "success"),
        create_icon_element("star", "right", 100, "gold")
    ]
    
    return {
        "id": scene_id,
        "scene_type": "summary",
        "narration": f"Let's recap what we've learned. {'. '.join(key_points)}.",
        "duration_seconds": duration,
        "draw_order": elements
    }


def outro_scene(message="See you in the next lesson!", duration=15):
    """Create an outro/CTA scene."""
    elements = [
        create_heading_element("Key Takeaway", "top", 44, "primary"),
        create_text_element(message, "center", 32, "accent"),
        create_icon_element("trophy", "below_title", 100, "gold")
    ]
    
    return {
        "id": "scene-outro",
        "scene_type": "outro",
        "narration": f"And that wraps it up! {message}",
        "duration_seconds": duration,
        "draw_order": elements
    }


# ── SCRIPT SCENARIOS ─────────────────────────────────────────────────────────

# Template script for "Amazon PPC Keyword Research"
AMAZON_PPC_KEYWORDS = {
    "title": "Amazon PPC Keyword Research",
    "topic": "How to research and select high-performing keywords for Amazon PPC campaigns",
    "generated": "2026-07-03T12:00:00Z",
    "total_duration_seconds": 360,
    "scenes": [
        intro_scene("Amazon PPC Keyword Research", "The foundation of every profitable campaign", 25),
        concept_scene("scene-1", "Why Keywords Matter", 
            "Keywords are the foundation of every Amazon PPC campaign. They determine when your ads show up, who sees them, and ultimately, whether you make a sale. Get your keywords right, and you'll attract buyers ready to purchase. Get them wrong, and you'll waste money on irrelevant clicks.",
            ["Control ad targeting & relevance", "Determine cost-per-click", "Separate winners from losers", "Scale profitable campaigns"],
            "target", 45),
        concept_scene("scene-2", "Three Keyword Types",
            "Amazon gives you three match types. Broad match casts the widest net and shows your ad for related searches. Phrase match targets searches containing your exact phrase. Exact match is the most precise, only showing your ad when the search term matches exactly.",
            ["🔵 Broad Match — Wide reach, low precision", "🟢 Phrase Match — Specific phrases", "🟠 Exact Match — High precision, low volume"],
            "target", 50),
        concept_scene("scene-3", "The Keyword Research Process",
            "Start with your product's core attributes. What is it? What does it do? Who is it for? Then expand using Amazon's auto-suggest, search term reports, and competitor ASINs. The goal is to build a list of high-volume, relevant keywords with manageable competition.",
            ["1. Brainstorm core product terms", "2. Use Amazon auto-suggest", "3. Mine search term reports", "4. Analyze competitor ASINs"],
            "magnifying_glass", 55),
        example_scene("scene-4", "Real Example: Bluetooth Speaker",
            "For a portable Bluetooth speaker, you might start with 'bluetooth speaker' then expand to: 'waterproof bluetooth speaker', 'portable speaker with bass', 'shower bluetooth speaker', 'outdoor wireless speaker'",
            "Core: bluetooth speaker → Expanded: waterproof, bass, portable, outdoor, shower",
            "computer", 50),
        summary_scene("scene-5", "Quick Recap",
            ["Keywords are the foundation of PPC", "Three match types: broad, phrase, exact", "Research: auto-suggest + reports + competitors", "Build a keyword list organized by theme"],
            30),
        outro_scene("Apply these techniques in your next campaign!", 15)
    ]
}

# Template script for "Amazon PPC Bid Optimization"
AMAZON_PPC_BIDS = {
    "title": "Amazon PPC Bid Optimization",
    "topic": "How to optimize bids to maximize ROI on Amazon PPC campaigns",
    "generated": "2026-07-03T12:00:00Z",
    "total_duration_seconds": 390,
    "scenes": [
        intro_scene("Amazon PPC Bid Optimization", "Spend smarter, not more", 25),
        concept_scene("scene-1", "Understanding Bids",
            "Your bid is the maximum you're willing to pay for a click. But the actual cost — your ACoS — depends on conversion rate, average order value, and competition. Smart bidding means finding the sweet spot between visibility and profitability.",
            ["Bid = max CPC you'll pay", "ACoS = Ad Spend / Revenue", "Target ACoS varies by product margin", "Bid too low = no impressions", "Bid too high = wasted spend"],
            "dollar", 50),
        concept_scene("scene-2", "The Bid Ladder Strategy",
            "Use a bid ladder: set aggressive bids for your best-converting keywords, moderate bids for middle performers, and low bids for exploratory terms. This ensures your budget goes where it works hardest.",
            ["🥇 High bid — Top performers (maintain)", "🥈 Medium bid — Exploratory (test)", "🥉 Low bid — Long-tail (expand)"],
            "chart_up", 50),
        concept_scene("scene-3", "Placement Multipliers",
            "Amazon lets you adjust bids by placement. Top of search usually converts best but costs more. Product pages are cheaper but have lower conversion. Use placement multipliers to bid aggressively where it matters.",
            ["Top of Search (premium placement)", "Product Pages (lower conversion)", "Rest of Search (balanced)"],
            "target", 45),
        example_scene("scene-4", "Real Example: Adjusting Bids",
            "If you're selling headphones at ₱1,500 with 20% margin, your max ACoS is 20%. Start bids at ₱5-8 for exact match, ₱3-5 for phrase, ₱1-3 for broad. Adjust weekly based on search term reports.",
            "Start conservative, analyze data, adjust based on performance",
            "computer", 50),
        summary_scene("scene-5", "Key Takeaways",
            ["Bids control visibility and cost", "Use bid ladder by performance tier", "Placement multipliers focus ad spend", "Weekly optimization is the key to success"],
            30),
        outro_scene("Optimize your bids and watch your ROI grow!", 15)
    ]
}

# Template script for "Product Listing Optimization"
AMAZON_LISTINGS = {
    "title": "Amazon Product Listing Optimization",
    "topic": "How to optimize product listings for higher conversion rates on Amazon",
    "generated": "2026-07-03T12:00:00Z",
    "total_duration_seconds": 420,
    "scenes": [
        intro_scene("Amazon Product Listing Optimization", "Turn browsers into buyers", 25),
        concept_scene("scene-1", "The Anatomy of a Perfect Listing",
            "A great product listing does three things: it informs, persuades, and converts. From the main image to the bullet points to the description, every element should push the customer one step closer to 'Add to Cart'.",
            ["📸 Main image — Hero shot, pure white background", "📝 Title — Keywords + benefits + brand", "🎯 Bullet points — Features → Benefits", "📄 Description — Story + specs"],
            "computer", 50),
        concept_scene("scene-2", "Image Strategy",
            "Your main image is the first thing shoppers see. It must be high-resolution, pure white background, and show the product clearly. Add 6+ images: lifestyle shots, size comparison, use cases, and feature highlights.",
            ["Main image: product only, white bg", "Lifestyle: product in use", "Infographic: key features", "Size/comparison: dimensions", "Video: product demo"],
            "magnifying_glass", 50),
        concept_scene("scene-3", "Writing Bullet Points That Sell",
            "Each bullet point should address one pain point and offer a solution. Start with the most important benefit. Use power words, include specifications naturally, and always answer 'What's in it for me?'",
            ["Start with biggest benefit", "Include specific numbers", "Address one pain point each", "Use power words (guaranteed, proven, exclusive)", "Include warranty/guarantee"],
            "star", 50),
        example_scene("scene-4", "Before vs After",
            "Before: 'Bluetooth speaker with good sound.' After: 'Portable Bluetooth Speaker with 360° HD Sound — 20-Hour Battery Life, IPX7 Waterproof, Built-in Mic & TWS Pairing for Outdoor Adventures.'",
            "Weak: Generic description → Strong: Feature-rich with specifics",
            "chart_up", 45),
        summary_scene("scene-5", "Quick Recap",
            ["Optimize every element of the listing", "Invest in professional images", "Write benefit-focused bullet points", "Include keywords naturally in title"],
            30),
        outro_scene("Optimize your listings and watch conversions soar!", 15)
    ]
}

# ── SCRIPT BY TOPIC ──────────────────────────────────────────────────────────

TOPIC_TEMPLATES = {
    "keyword research": AMAZON_PPC_KEYWORDS,
    "keyword targeting": AMAZON_PPC_KEYWORDS,
    "ppc keywords": AMAZON_PPC_KEYWORDS,
    "bid optimization": AMAZON_PPC_BIDS,
    "ppc bids": AMAZON_PPC_BIDS,
    "bidding": AMAZON_PPC_BIDS,
    "listing optimization": AMAZON_LISTINGS,
    "product listing": AMAZON_LISTINGS,
    "amazon listing": AMAZON_LISTINGS,
}


def find_template(topic):
    """Find a matching template for the given topic."""
    topic_lower = topic.lower()
    for key, template in TOPIC_TEMPLATES.items():
        if key in topic_lower:
            return template
    return None


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Generate whiteboard video script")
    parser.add_argument("--topic", required=True, help="Video topic")
    parser.add_argument("--title", help="Video title (default: auto from topic)")
    parser.add_argument("--output", default="scenes.json", help="Output JSON file")
    parser.add_argument("--list-templates", action="store_true", help="List available templates")
    
    args = parser.parse_args()
    
    if args.list_templates:
        print("Available topic templates:")
        for key in sorted(TOPIC_TEMPLATES.keys()):
            template = TOPIC_TEMPLATES[key]
            print(f"  '{key}' → {template['title']} ({template['total_duration_seconds']}s)")
        return
    
    # Try template match
    template = find_template(args.topic)
    if template:
        script = template
        if args.title:
            script["title"] = args.title
        script["generated"] = datetime.utcnow().isoformat()
        
        print(f"📋 Using template: {template['title']}")
        print(f"   {len(template['scenes'])} scenes, {template['total_duration_seconds']}s total")
    else:
        # Basic script structure for unknown topics
        print(f"📝 No exact template for '{args.topic}'")
        print(f"   Generating basic script structure...")
        
        script = create_script_structure(
            args.title or args.topic.title(),
            args.topic,
            [
                intro_scene(args.title or args.topic.title(), f"Understanding {args.topic}", 20),
                concept_scene("scene-1", f"What is {args.topic}?", 
                    f"In this section, we'll explore {args.topic} and understand why it matters.",
                    ["Core concept explained", "Why it's important", "Key components"],
                    "lightbulb", 40),
                concept_scene("scene-2", f"How {args.topic} Works",
                    f"Let's break down how {args.topic} works in practice.",
                    ["Step 1: Understand the basics", "Step 2: Apply the concepts", "Step 3: Measure results"],
                    "gear", 40),
                summary_scene("scene-3", "Key Takeaways",
                    [f"{args.topic} is essential for success", "Follow the proven process", "Measure and optimize"],
                    25),
                outro_scene("Put this knowledge into practice!", 15)
            ]
        )
    
    with open(args.output, "w") as f:
        json.dump(script, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Script saved to {args.output}")
    scenes = script.get("scenes", [])
    print(f"   Scenes: {len(scenes)}")
    
    # Print scene summary
    for s in scenes:
        els = s.get("draw_order", [])
        print(f"   • {s['id']}: {s['scene_type']} ({s['duration_seconds']}s) — {len(els)} elements")


if __name__ == "__main__":
    main()
