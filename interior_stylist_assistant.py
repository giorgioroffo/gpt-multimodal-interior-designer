"""
Interior Stylist AI Assistant - Multi-modal Room Makeover System

Author: Dr Giorgio Roffo
Year: 2025-2026

Reference: Roffo, G., 2024. Exploring advanced large language models with llmsuite. 
arXiv preprint arXiv:2407.12036.

Educational Purpose: This project demonstrates how to use LLMs for:
- Conversational AI with function calling
- Text-to-speech (TTS) audio generation
- Image generation for visual content

A multi-modal AI assistant for RoomStylistAI with:
- Tool calling for catalog lookup (items, prices, sizes, style tags)
- Image generation for moodboards / room concepts
- Text-to-speech audio generation for the makeover plan
- Gradio web interface
"""

import os
import json
import base64
import random
from io import BytesIO
from dotenv import load_dotenv
from openai import OpenAI
import gradio as gr
import sqlite3
from PIL import Image


# Initialization
load_dotenv(override=True)

openai_api_key = os.getenv('OPENAI_API_KEY')
if openai_api_key:
    print(f"OpenAI API Key exists and begins {openai_api_key[:8]}")
else:
    print("OpenAI API Key not set")

MODEL = "gpt-4o-mini"
openai = OpenAI()

DB = "catalog.db"

# System message for the AI assistant
system_message = """
You are a helpful interior stylist assistant for RoomStylistAI.
Give short, courteous answers, no more than 1 sentence.
Always be accurate. If you don't know the answer, say so.
When users ask for item suggestions, prices, sizes, or availability, use the catalog search tool.
Provide actionable recommendations: style, palette, layout, items, and a step-by-step plan.
Reference item names and key specs from catalog results.
"""


# Categories and style data for generating items
CATEGORIES = [
    "sofa", "bed", "chair", "table", "desk", "shelf", "cabinet", "wardrobe",
    "lamp", "rug", "curtain", "cushion", "plant", "art", "mirror", "vase",
    "bookshelf", "ottoman", "sideboard", "dining_set", "coffee_table", "nightstand"
]

STYLE_TAGS = [
    "japandi", "scandi", "industrial", "modern", "minimal", "cozy", "rustic",
    "bohemian", "mid-century", "contemporary", "vintage", "coastal", "farmhouse",
    "art-deco", "maximalist", "wabi-sabi", "zen", "eclectic", "traditional"
]

ROOM_TYPES = ["bedroom", "living_room", "office", "kitchen", "dining_room", "bathroom"]

MATERIALS = [
    "oak", "walnut", "pine", "metal", "glass", "marble", "ceramic", "fabric",
    "leather", "rattan", "bamboo", "concrete", "stone", "plastic", "mdf"
]

COLORS = [
    "white", "black", "beige", "gray", "navy", "sage", "terracotta", "cream",
    "charcoal", "taupe", "sand", "ivory", "ebony", "natural", "brown"
]


def generate_item_name(category, material, style):
    """Generate a plausible item name"""
    prefixes = ["Kairo", "Nordic", "Zen", "Urban", "Cozy", "Modern", "Classic", "Elegant", "Minimal"]
    suffixes = ["Collection", "Series", "Edition", "Design", "Style"]
    
    prefix = random.choice(prefixes)
    suffix = random.choice(suffixes) if random.random() > 0.7 else ""
    
    if category in ["sofa", "bed", "table"]:
        size_hint = random.choice(["", "120cm", "150cm", "180cm", "200cm", "240cm"])
        name = f"{prefix} {material.capitalize()} {category.capitalize()}"
        if size_hint:
            name += f" {size_hint}"
    else:
        name = f"{prefix} {category.capitalize()}"
    
    if suffix:
        name += f" {suffix}"
    
    return name


def generate_dimensions(category):
    """Generate realistic dimensions based on category"""
    if category == "sofa":
        return (180 + random.randint(0, 120), 80 + random.randint(0, 20), 70 + random.randint(0, 15))
    elif category == "bed":
        return (200 + random.randint(0, 20), 100 + random.randint(0, 60), 50 + random.randint(0, 20))
    elif category == "table":
        return (100 + random.randint(0, 100), 60 + random.randint(0, 80), 70 + random.randint(0, 10))
    elif category == "chair":
        return (50 + random.randint(0, 20), 50 + random.randint(0, 20), 80 + random.randint(0, 20))
    elif category == "shelf" or category == "bookshelf":
        return (80 + random.randint(0, 100), 30 + random.randint(0, 20), 150 + random.randint(0, 50))
    elif category == "lamp":
        return (20 + random.randint(0, 15), 20 + random.randint(0, 15), 100 + random.randint(0, 80))
    elif category == "rug":
        return (120 + random.randint(0, 180), 80 + random.randint(0, 120), 1)
    else:
        return (50 + random.randint(0, 100), 40 + random.randint(0, 80), 50 + random.randint(0, 100))


def generate_price(category):
    """Generate realistic price based on category"""
    base_prices = {
        "sofa": (300, 1500),
        "bed": (200, 1200),
        "chair": (50, 400),
        "table": (100, 800),
        "desk": (150, 900),
        "shelf": (80, 500),
        "cabinet": (200, 1000),
        "wardrobe": (300, 1500),
        "lamp": (30, 200),
        "rug": (50, 600),
        "curtain": (40, 300),
        "cushion": (15, 80),
        "plant": (10, 150),
        "art": (50, 500),
        "mirror": (60, 400),
        "vase": (20, 200),
        "bookshelf": (100, 600),
        "ottoman": (80, 400),
        "sideboard": (200, 900),
        "dining_set": (400, 2000),
        "coffee_table": (100, 700),
        "nightstand": (80, 400)
    }
    
    min_price, max_price = base_prices.get(category, (50, 500))
    return round(random.uniform(min_price, max_price), 2)


def populate_catalog_database():
    """Populate the catalog database with ~1000 items"""
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        
        items_created = 0
        for i in range(1000):
            category = random.choice(CATEGORIES)
            material = random.choice(MATERIALS)
            style_tags_list = random.sample(STYLE_TAGS, k=random.randint(1, 3))
            style_tags_str = ", ".join(style_tags_list)
            room_type = random.choice(ROOM_TYPES)
            color = random.choice(COLORS)
            
            name = generate_item_name(category, material, style_tags_list[0])
            width, depth, height = generate_dimensions(category)
            price = generate_price(category)
            url = f"https://roomstylistai.com/catalog/item/{i+1}"
            
            cursor.execute('''
                INSERT OR REPLACE INTO items 
                (id, name, category, style_tags, price, width_cm, depth_cm, height_cm, 
                 color, material, room_type, url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (i+1, name, category, style_tags_str, price, width, depth, height, 
                  color, material, room_type, url))
            
            items_created += 1
        
        conn.commit()
        print(f"Catalog populated with {items_created} items")


def setup_catalog_database():
    """Initialize the catalog database with the items table"""
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        
        # Create items table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                style_tags TEXT,
                price REAL NOT NULL,
                width_cm REAL,
                depth_cm REAL,
                height_cm REAL,
                color TEXT,
                material TEXT,
                room_type TEXT,
                url TEXT,
                UNIQUE(name, category)
            )
        ''')
        
        # Check if database is empty
        cursor.execute('SELECT COUNT(*) FROM items')
        count = cursor.fetchone()[0]
        
        conn.commit()
        
        if count == 0:
            print("Database is empty. Populating catalog...")
            populate_catalog_database()
        else:
            print(f"Database already contains {count} items")


def search_catalog_items(room_type=None, style=None, budget_max=None, 
                         category=None, needs=None, max_results=8):
    """Search the catalog for items matching the given criteria"""
    print(f"CATALOG TOOL CALLED: Searching items for room={room_type}, style={style}, budget_max={budget_max}, category={category}", flush=True)
    
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        
        # Build query dynamically
        query = "SELECT name, category, style_tags, price, width_cm, depth_cm, height_cm, color, material, url FROM items WHERE 1=1"
        params = []
        
        if room_type:
            query += " AND room_type = ?"
            params.append(room_type.lower())
        
        if style:
            query += " AND style_tags LIKE ?"
            params.append(f"%{style.lower()}%")
        
        if budget_max:
            query += " AND price <= ?"
            params.append(float(budget_max))
        
        if category:
            query += " AND category = ?"
            params.append(category.lower())
        
        if needs:
            needs_lower = needs.lower()
            if "storage" in needs_lower:
                query += " AND category IN ('cabinet', 'wardrobe', 'shelf', 'bookshelf', 'sideboard')"
            elif "lighting" in needs_lower:
                query += " AND category = 'lamp'"
            elif "seating" in needs_lower:
                query += " AND category IN ('sofa', 'chair', 'ottoman')"
        
        query += " ORDER BY price ASC LIMIT ?"
        params.append(max_results)
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        
        if not results:
            return "No items found matching your criteria. Try adjusting your filters."
        
        # Format results
        items_text = []
        for item in results:
            name, cat, style_tags, price, width, depth, height, color, material, url = item
            dims = f"{width}×{depth}×{height}cm" if width and depth and height else "dimensions vary"
            items_text.append(
                f"{name} ({cat}) - €{price:.2f}, {dims}, {color}, {material}, styles: {style_tags}"
            )
        
        return f"Found {len(results)} items:\n" + "\n".join(items_text[:max_results])


def handle_tool_calls_and_return_design_context(message):
    """Handle tool calls and return both responses and design context"""
    responses = []
    design_context = {
        "room_type": None,
        "style": None,
        "items": []
    }
    
    for tool_call in message.tool_calls:
        if tool_call.function.name == "search_catalog_items":
            arguments = json.loads(tool_call.function.arguments)
            room_type = arguments.get('room_type')
            style = arguments.get('style')
            budget_max = arguments.get('budget_max')
            category = arguments.get('category')
            needs = arguments.get('needs')
            max_results = arguments.get('max_results', 8)
            
            # Update design context
            if room_type:
                design_context["room_type"] = room_type
            if style:
                design_context["style"] = style
            
            catalog_results = search_catalog_items(
                room_type=room_type,
                style=style,
                budget_max=budget_max,
                category=category,
                needs=needs,
                max_results=max_results
            )
            
            # Extract item names from results for context
            if "Found" in catalog_results:
                lines = catalog_results.split("\n")[1:]  # Skip "Found X items:"
                for line in lines[:3]:  # Top 3 items
                    if "(" in line:
                        item_name = line.split(" (")[0]
                        design_context["items"].append(item_name)
            
            responses.append({
                "role": "tool",
                "content": catalog_results,
                "tool_call_id": tool_call.id
            })
    
    return responses, design_context


def generate_moodboard(design_context):
    """Generate a moodboard/room concept image using DALL-E-3"""
    room_type = design_context.get("room_type", "room")
    style = design_context.get("style", "modern minimal")
    items_hint = ", ".join(design_context.get("items", [])[:3]) if design_context.get("items") else ""
    
    prompt = f"A clean interior design presentation moodboard for a {style} {room_type}"
    if items_hint:
        prompt += f" featuring {items_hint}"
    prompt += ", showing furniture layout, color palette, and styling elements in a professional interior design board style, minimalist and elegant"
    
    image_response = openai.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size="1024x1024",
        n=1,
        response_format="b64_json",
    )
    image_base64 = image_response.data[0].b64_json
    image_data = base64.b64decode(image_base64)
    return Image.open(BytesIO(image_data))


def speak_reply(message):
    """Convert text message to speech audio using GPT-4o-mini TTS"""
    response = openai.audio.speech.create(
        model="gpt-4o-mini-tts",
        voice="onyx",  # Also, try replacing onyx with alloy or coral
        input=message
    )
    return response.content


def chat_response(message, history):
    """Chat function that handles user messages, tool calls, and generates responses with audio and images"""
    if not message or not message.strip():
        return history, None, None
    
    # Add user message to history
    history = history or []
    history.append({"role": "user", "content": message})
    
    # Convert history to messages format
    messages_list = [{"role": h["role"], "content": h["content"]} for h in history]
    messages = [{"role": "system", "content": system_message}] + messages_list
    
    response = openai.chat.completions.create(model=MODEL, messages=messages, tools=tools)
    design_context = {"room_type": None, "style": None, "items": []}
    image = None

    while response.choices[0].finish_reason == "tool_calls":
        msg = response.choices[0].message
        responses, design_context = handle_tool_calls_and_return_design_context(msg)
        messages.append(msg)
        messages.extend(responses)
        response = openai.chat.completions.create(model=MODEL, messages=messages, tools=tools)

    reply = response.choices[0].message.content
    
    # Add assistant reply to history
    history.append({"role": "assistant", "content": reply})
    
    voice = speak_reply(reply)

    # Generate image if we have design context
    if design_context.get("room_type") or design_context.get("style") or design_context.get("items"):
        image = generate_moodboard(design_context)
    
    # Return updated history and additional outputs
    return history, voice, image


# Define the tool for function calling
catalog_search_function = {
    "name": "search_catalog_items",
    "description": "Search the interior catalog for furniture and decor items matching room type, style, budget, and other criteria.",
    "parameters": {
        "type": "object",
        "properties": {
            "room_type": {
                "type": "string",
                "description": "The room type: bedroom, living_room, office, kitchen, dining_room, bathroom",
            },
            "style": {
                "type": "string",
                "description": "Interior style: japandi, scandi, industrial, modern, minimal, cozy, rustic, bohemian, etc.",
            },
            "budget_max": {
                "type": "number",
                "description": "Maximum budget in euros",
            },
            "category": {
                "type": "string",
                "description": "Item category filter: sofa, bed, chair, table, lamp, rug, shelf, etc.",
            },
            "needs": {
                "type": "string",
                "description": "Specific needs: storage, lighting, seating, etc.",
            },
            "max_results": {
                "type": "integer",
                "description": "Maximum number of results to return (default 8)",
            },
        },
        "required": [],
        "additionalProperties": False
    }
}
tools = [{"type": "function", "function": catalog_search_function}]


def main():
    """Main function to setup catalog database and launch the Gradio interface"""
    # Initialize catalog database
    setup_catalog_database()
    
    # UI definition using Gradio Blocks with dark mode CSS
    with gr.Blocks(title="RoomStylistAI — Multi-modal Interior Stylist") as ui:
        # Inject dark mode CSS
        gr.HTML("""
        <style>
            :root {
                --gradio-body-background-fill: #0f172a !important;
                --gradio-body-text-color: #e2e8f0 !important;
                --gradio-background-fill-primary: #1e293b !important;
                --gradio-background-fill-secondary: #334155 !important;
                --gradio-border-color-primary: #475569 !important;
                --gradio-text-color-body: #e2e8f0 !important;
            }
            body, .gradio-container {
                background-color: #0f172a !important;
                color: #e2e8f0 !important;
            }
            .gradio-container .gradio-box {
                background-color: #1e293b !important;
                color: #e2e8f0 !important;
            }
            /* Chat box styling */
            textarea[data-testid="textbox"] {
                background-color: #1e293b !important;
                border: 2px solid #475569 !important;
                border-radius: 12px !important;
                padding: 12px 16px !important;
                color: #e2e8f0 !important;
                font-size: 16px !important;
                resize: vertical !important;
            }
            textarea[data-testid="textbox"]:focus {
                border-color: #667eea !important;
                outline: none !important;
                box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1) !important;
            }
            textarea[data-testid="textbox"]::placeholder {
                color: #94a3b8 !important;
            }
            /* Send button styling */
            button[data-testid="button"] {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
                border: none !important;
                border-radius: 12px !important;
                color: white !important;
                font-weight: 600 !important;
                padding: 12px 24px !important;
                height: auto !important;
                transition: all 0.3s ease !important;
            }
            button[data-testid="button"]:hover {
                transform: translateY(-2px) !important;
                box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4) !important;
            }
            button[data-testid="button"]:active {
                transform: translateY(0) !important;
            }
        </style>
        """)
        gr.Markdown("""
        <div style="text-align: center; padding: 20px;">
            <h1 style="font-size: 2.5em; margin-bottom: 10px; color: #ffffff; text-shadow: 2px 2px 4px rgba(0,0,0,0.5); font-weight: bold;">✨ RoomStylistAI ✨</h1>
            <p style="font-size: 1.1em; color: #cbd5e1; margin-bottom: 20px;">
                <em>Your AI-Powered Interior Design Studio</em>
            </p>
            <p style="color: #e2e8f0; margin-bottom: 5px;">
                <strong>Author:</strong> Dr Giorgio Roffo (2025-2026)
            </p>
            <p style="color: #cbd5e1; margin-bottom: 5px; font-size: 0.9em;">
                <em>Educational Project - Demonstrating LLM capabilities for Chat, TTS, and Image Generation</em>
            </p>
        </div>
        
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 25px; border-radius: 15px; margin: 20px 0; color: white;">
            <h2 style="color: white; margin-top: 0;">🎨 Transform Your Space</h2>
            <p style="font-size: 1.05em; line-height: 1.6; color: white;">
                Describe your vision—room type, style, and budget—and watch the magic happen. 
                Get instant access to <strong>1000+ curated items</strong> from our catalog, 
                stunning AI-generated moodboards, and a personalized makeover plan narrated just for you.
            </p>
        </div>
        
        <div style="background: #1e293b; padding: 20px; border-radius: 10px; margin: 20px 0; border: 1px solid #334155;">
            <h3 style="color: #e2e8f0; margin-top: 0;">🚀 What You'll Get:</h3>
            <ul style="line-height: 2; color: #cbd5e1;">
                <li><strong style="color: #e2e8f0;">Curated Catalog:</strong> Handpicked furniture & decor with prices, dimensions, and specs</li>
                <li><strong style="color: #e2e8f0;">Visual Moodboards:</strong> AI-crafted room concepts that bring your style to life</li>
                <li><strong style="color: #e2e8f0;">Audio Guide:</strong> Your personalized makeover plan, spoken aloud</li>
            </ul>
        </div>
        
        <div style="background: #1e293b; padding: 20px; border-left: 4px solid #fbbf24; border-radius: 5px; margin: 20px 0; border: 1px solid #334155;">
            <h3 style="color: #fbbf24; margin-top: 0;">💡 Try These Prompts:</h3>
            <div style="font-family: 'Courier New', monospace; background: #0f172a; padding: 15px; border-radius: 5px; margin-top: 10px; border: 1px solid #334155;">
                <div style="margin: 8px 0; color: #cbd5e1;">🎯 <code style="color: #60a5fa; background: transparent; padding: 2px 4px;">"Small bedroom, €300, cozy Japandi, need storage"</code></div>
                <div style="margin: 8px 0; color: #cbd5e1;">🎯 <code style="color: #60a5fa; background: transparent; padding: 2px 4px;">"Living room refresh, modern industrial, under €500"</code></div>
                <div style="margin: 8px 0; color: #cbd5e1;">🎯 <code style="color: #60a5fa; background: transparent; padding: 2px 4px;">"Office space, minimal style, €200 budget"</code></div>
            </div>
        </div>
        
        <p style="text-align: center; color: #94a3b8; font-size: 0.9em; margin-top: 30px;">
            <em>Powered by DALL-E-3 • AI-generated content for demonstration purposes</em>
        </p>
        """)
        
        with gr.Row():
            chatbot = gr.Chatbot(height=500, show_label=False)
            image_output = gr.Image(height=500, interactive=False, label="Room Moodboard")
        with gr.Row():
            audio_output = gr.Audio(autoplay=True, label="Makeover Plan Audio")
        
        # Create text input with submit button in the same row
        with gr.Row():
            msg = gr.Textbox(
                label="",
                placeholder="💬 Describe your room, style, and budget... (e.g., Small bedroom, €300, cozy Japandi, need storage)",
                show_label=False,
                container=False,
                scale=9
            )
            # Submit button (will appear next to the input box)
            submit_btn = gr.Button("Send", variant="primary", scale=1, min_width=80)
        
        # Connect submit events (both Enter key and button click)
        msg.submit(
            chat_response,
            inputs=[msg, chatbot],
            outputs=[chatbot, audio_output, image_output]
        ).then(
            lambda: "",  # Clear the message box
            outputs=[msg]
        )
        
        submit_btn.click(
            chat_response,
            inputs=[msg, chatbot],
            outputs=[chatbot, audio_output, image_output]
        ).then(
            lambda: "",  # Clear the message box
            outputs=[msg]
        )

    # Launch the interface
    ui.launch(inbrowser=True)


if __name__ == "__main__":
    main()

