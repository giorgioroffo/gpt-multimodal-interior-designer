"""
Utility script to inspect the catalog database

Author: Dr Giorgio Roffo
Year: 2025-2026

Reference: Roffo, G., 2024. Exploring advanced large language models with llmsuite. 
arXiv preprint arXiv:2407.12036.

Educational Purpose: Part of an educational project demonstrating LLM capabilities.

Usage:
    python inspect_catalog.py                    # Show summary stats
    python inspect_catalog.py --sample 10        # Show 10 sample items
    python inspect_catalog.py --category sofa     # Show all sofas
    python inspect_catalog.py --style japandi      # Show items with japandi style
    python inspect_catalog.py --room bedroom      # Show bedroom items
    python inspect_catalog.py --all               # Show all items (warning: 1000 items!)
"""

import sqlite3
import sys
import argparse

DB = "catalog.db"


def get_stats():
    """Get database statistics"""
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        
        # Total items
        cursor.execute('SELECT COUNT(*) FROM items')
        total = cursor.fetchone()[0]
        
        # Items by category
        cursor.execute('SELECT category, COUNT(*) FROM items GROUP BY category ORDER BY COUNT(*) DESC')
        by_category = cursor.fetchall()
        
        # Items by room type
        cursor.execute('SELECT room_type, COUNT(*) FROM items GROUP BY room_type ORDER BY COUNT(*) DESC')
        by_room = cursor.fetchall()
        
        # Price range
        cursor.execute('SELECT MIN(price), MAX(price), AVG(price) FROM items')
        min_price, max_price, avg_price = cursor.fetchone()
        
        return {
            'total': total,
            'by_category': by_category,
            'by_room': by_room,
            'min_price': min_price,
            'max_price': max_price,
            'avg_price': avg_price
        }


def show_items(limit=None, category=None, style=None, room_type=None):
    """Show items from the database"""
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        
        query = "SELECT id, name, category, style_tags, price, width_cm, depth_cm, height_cm, color, material, room_type FROM items WHERE 1=1"
        params = []
        
        if category:
            query += " AND category = ?"
            params.append(category.lower())
        
        if style:
            query += " AND style_tags LIKE ?"
            params.append(f"%{style.lower()}%")
        
        if room_type:
            query += " AND room_type = ?"
            params.append(room_type.lower())
        
        query += " ORDER BY id"
        
        if limit:
            query += f" LIMIT {limit}"
        
        cursor.execute(query, params)
        items = cursor.fetchall()
        
        return items


def print_stats():
    """Print database statistics"""
    stats = get_stats()
    
    print("=" * 70)
    print("📊 CATALOG DATABASE STATISTICS")
    print("=" * 70)
    print(f"\n📦 Total Items: {stats['total']}")
    print(f"\n💰 Price Range: €{stats['min_price']:.2f} - €{stats['max_price']:.2f}")
    print(f"   Average Price: €{stats['avg_price']:.2f}")
    
    print("\n📂 Items by Category:")
    print("-" * 70)
    for category, count in stats['by_category']:
        print(f"   {category:20s} : {count:4d} items")
    
    print("\n🏠 Items by Room Type:")
    print("-" * 70)
    for room, count in stats['by_room']:
        print(f"   {room:20s} : {count:4d} items")
    print("=" * 70)


def print_items(items):
    """Print items in a formatted way"""
    if not items:
        print("No items found matching your criteria.")
        return
    
    print(f"\n📋 Found {len(items)} items:\n")
    print("=" * 120)
    print(f"{'ID':<6} {'Name':<35} {'Category':<15} {'Price':<10} {'Dimensions':<20} {'Style':<20}")
    print("=" * 120)
    
    for item in items:
        item_id, name, category, style_tags, price, width, depth, height, color, material, room_type = item
        dims = f"{width}×{depth}×{height}cm" if width and depth and height else "N/A"
        style_display = style_tags[:18] + "..." if style_tags and len(style_tags) > 18 else (style_tags or "N/A")
        name_display = name[:33] + "..." if len(name) > 33 else name
        
        print(f"{item_id:<6} {name_display:<35} {category:<15} €{price:<9.2f} {dims:<20} {style_display:<20}")
    
    print("=" * 120)
    
    # Show details for first item
    if items:
        item = items[0]
        item_id, name, category, style_tags, price, width, depth, height, color, material, room_type = item
        print(f"\n📌 Sample Item Details (ID: {item_id}):")
        print(f"   Name: {name}")
        print(f"   Category: {category}")
        print(f"   Style Tags: {style_tags}")
        print(f"   Price: €{price:.2f}")
        print(f"   Dimensions: {width}×{depth}×{height}cm")
        print(f"   Color: {color}")
        print(f"   Material: {material}")
        print(f"   Room Type: {room_type}")


def main():
    parser = argparse.ArgumentParser(description='Inspect the catalog database')
    parser.add_argument('--sample', type=int, help='Show N sample items')
    parser.add_argument('--category', type=str, help='Filter by category')
    parser.add_argument('--style', type=str, help='Filter by style tag')
    parser.add_argument('--room', type=str, help='Filter by room type')
    parser.add_argument('--all', action='store_true', help='Show all items (warning: 1000 items!)')
    
    args = parser.parse_args()
    
    # Check if database exists
    import os
    if not os.path.exists(DB):
        print(f"❌ Database file '{DB}' not found!")
        print(f"   Run 'python interior_stylist_assistant.py' first to create and populate the database.")
        sys.exit(1)
    
    # Show stats
    print_stats()
    
    # Show items based on arguments
    if args.all:
        items = show_items()
        print_items(items)
    elif args.sample:
        items = show_items(limit=args.sample)
        print_items(items)
    elif args.category or args.style or args.room:
        items = show_items(category=args.category, style=args.style, room_type=args.room)
        print_items(items)
    else:
        # Default: show 5 sample items
        items = show_items(limit=5)
        print("\n" + "=" * 70)
        print("📋 Sample Items (use --sample N, --category X, --style Y, --room Z for more)")
        print("=" * 70)
        print_items(items)


if __name__ == "__main__":
    main()

