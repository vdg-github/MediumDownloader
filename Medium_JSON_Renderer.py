import json
import sys
import os
import re
import urllib.request
import argparse

def sanitize_filename(name):
    # Rửa trôi các ký tự cấm trong tên file Windows
    clean = re.sub(r'[\\/*?:"<>|]', "", name)
    return clean[:100].strip() # Giới hạn 100 ký tự

def download_image(img_url, save_path):
    try:
        req = urllib.request.Request(img_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response, open(save_path, 'wb') as out_file:
            data = response.read()
            out_file.write(data)
        return True
    except Exception as e:
        print(f"      [!] Failed to download image {img_url}: {e}")
        return False

def render_json_to_html(json_file, download_images=True, raw_mode=False):
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    try:
        post_data = data.get("data", {}).get("post", {})
        if not post_data:
            post_data = data
            
        content = post_data.get("content", {}).get("bodyModel", {}).get("paragraphs", [])
        if not content:
            print("[!] Could not find paragraphs data in JSON. GraphQL structure may have changed.")
            return
    except Exception as e:
        print("[!] Error reading JSON structure:", e)
        return

    raw_title = post_data.get('title', 'Medium_Article')
    safe_title = sanitize_filename(raw_title)
    if not safe_title: safe_title = "Medium_Article"
    
    out_file = f"{safe_title}.html"
    assets_dir = f"{safe_title}_assets"
    if raw_mode:
        out_file = f"{safe_title}_raw.html"
    
    if download_images:
        os.makedirs(assets_dir, exist_ok=True)
        print(f"[*] Downloading images offline to: {assets_dir}/")

    if raw_mode:
        html_head = f"<html><head><meta charset='utf-8'><title>{raw_title} (Raw)</title><style> body {{ font-family: sans-serif; max-width: 800px; margin: 0 auto; line-height: 1.6; background: #fff; padding: 20px; color: #333; }} img {{ max-width: 100%; border-radius: 8px; }} pre {{ background: #f4f4f4; padding: 15px; border-radius: 5px; overflow-x: auto; }} blockquote {{ border-left: 4px solid #ccc; padding-left: 15px; font-style: italic; color: #555; }} a {{ color: #007bff; text-decoration: none; }} </style></head><body>"
    else:
        html_head = f"""<!DOCTYPE html>
<html lang='en'>
<head>
<meta charset='utf-8'>
<meta name='viewport' content='width=device-width, initial-scale=1.0'>
<title>{raw_title}</title>
<style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu, Cantarell, sans-serif; line-height: 1.8; color: #d4d4d4; max-width: 850px; margin: 0 auto; padding: 40px 20px; background: #0d1117; word-wrap: break-word; }}
    h1, h2, h3 {{ color: #f0f6fc; margin-top: 2em; margin-bottom: 0.5em; font-weight: 700; line-height: 1.3;}}
    h1 {{ font-size: 2.8em; text-align: center; margin-bottom: 1em; }}
    p {{ margin-bottom: 1.5em; font-size: 1.15em; }}
    code {{ background: rgba(240, 246, 252, 0.15); color: #ffab70; padding: 0.2em 0.4em; border-radius: 4px; font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: 0.9em; }}
    pre {{ background: #161b22; color: #f0f6fc; padding: 1.5em; border-radius: 8px; overflow-x: auto; margin: 1.5em 0; border: 1px solid #30363d;}}
    pre code {{ background: none; color: inherit; padding: 0; }}
    blockquote {{ border-left: 4px solid #30363d; padding-left: 1em; margin-left: 0; color: #8b949e; font-style: italic; }}
    a {{ color: #58a6ff; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    figure {{ margin: 2em 0; text-align: center; }}
</style>
<script>
class ZoomableImage extends HTMLElement {{
    constructor() {{
        super();
        this.attachShadow({{ mode: 'open' }});
        this.zoomed = false;
    }}
    connectedCallback() {{
        this.src = this.getAttribute('src');
        this.alt = this.getAttribute('alt') || 'Image';
        this.render();
    }}
    toggleZoom() {{
        this.zoomed = !this.zoomed;
        document.body.style.overflow = this.zoomed ? 'hidden' : 'auto';
        this.render();
    }}
    render() {{
        this.shadowRoot.innerHTML = `
          <style>
              :host {{ display: block; margin: 2em auto; text-align: center; }}
              img.thumbnail {{ max-width: 85%; max-height: 450px; object-fit: contain; border-radius: 8px; cursor: zoom-in; transition: transform 0.2s ease, box-shadow 0.2s; box-shadow: 0 4px 12px rgba(0,0,0,0.5); }}
              img.thumbnail:hover {{ transform: scale(1.02); box-shadow: 0 6px 16px rgba(0,0,0,0.7); }}
              .overlay {{ position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0, 0, 0, 0.9); backdrop-filter: blur(8px); z-index: 1000; display: flex; align-items: center; justify-content: center; cursor: zoom-out; animation: fadeIn 0.2s ease; }}
              .zoomed {{ max-width: 95vw; max-height: 95vh; border-radius: 6px; box-shadow: 0 20px 50px rgba(0,0,0,0.8); animation: scaleUp 0.2s ease; }}
              @keyframes fadeIn {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
              @keyframes scaleUp {{ from {{ transform: scale(0.95); }} to {{ transform: scale(1); }} }}
          </style>
          <img class="thumbnail" src="${{this.src}}" alt="${{this.alt}}" title="Click to expand">
          ${{this.zoomed ? `<div class="overlay"><img class="zoomed" src="${{this.src}}" alt="${{this.alt}}"></div>` : ''}}
        `;
        this.shadowRoot.querySelector('.thumbnail').addEventListener('click', () => this.toggleZoom());
        if (this.zoomed) {{
            this.shadowRoot.querySelector('.overlay').addEventListener('click', () => this.toggleZoom());
        }}
    }}
}}
customElements.define('zoomable-image', ZoomableImage);
</script>
</head>
<body>
"""
    html_out = [html_head]
    
    html_out.append(f"<h1>{raw_title}</h1>")
    
    for p in content:
        text = p.get("text", "")
        p_type = p.get("type", "P")
        markups = p.get("markups", [])
        
        # Xử lý hình ảnh
        if p_type == "IMG":
            metadata = p.get("metadata", {})
            img_id = metadata.get("id")
            if img_id:
                img_url = f"https://miro.medium.com/v2/resize:fit:1200/{img_id}"
                alt = metadata.get("alt", "")
                
                if download_images:
                    ext = ".jpg"
                    if "." in img_id[-6:]: ext = "." + img_id.split(".")[-1]
                    raw_name = img_id.split('.')[0]
                    safe_name = sanitize_filename(raw_name)  # Clean asterisks or wildcards
                    local_img_name = f"{safe_name}{ext}"
                    local_img_path = os.path.join(assets_dir, local_img_name)
                    
                    if download_image(img_url, local_img_path):
                        if raw_mode:
                            html_out.append(f'<figure><img src="{assets_dir}/{local_img_name}" alt="{alt}"></figure>')
                        else:
                            html_out.append(f'<figure><zoomable-image src="{assets_dir}/{local_img_name}" alt="{alt}"></zoomable-image></figure>')
                    else:
                        if raw_mode:
                            html_out.append(f'<figure><img src="{img_url}" alt="{alt}"></figure>')
                        else:
                            html_out.append(f'<figure><zoomable-image src="{img_url}" alt="{alt}"></zoomable-image></figure>')
                else:
                    if raw_mode:
                        html_out.append(f'<figure><img src="{img_url}" alt="{alt}"></figure>')
                    else:
                        html_out.append(f'<figure><zoomable-image src="{img_url}" alt="{alt}"></zoomable-image></figure>')
            continue
            
        # Áp dụng markups
        if text:
            text = text.replace("&", "\uE000").replace("<", "\uE001").replace(">", "\uE002")
            
        if markups and text:
            inserts = []
            for m in markups:
                start = m.get("start", 0)
                end = m.get("end", 0)
                mtype = m.get("type")
                
                open_tag, close_tag = "", ""
                if mtype == "STRONG": open_tag, close_tag = "<b>", "</b>"
                elif mtype == "EM": open_tag, close_tag = "<i>", "</i>"
                elif mtype == "CODE": open_tag, close_tag = "<code>", "</code>"
                elif mtype == "A": 
                    href = m.get("href", "#")
                    href = href.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    open_tag, close_tag = f'<a href="{href}" target="_blank">', "</a>"
                
                if open_tag:
                    inserts.append((start, open_tag))
                    inserts.append((end, close_tag))
                    
            inserts.sort(key=lambda x: (-x[0], x[1].startswith("</")))
            
            for idx, tag in inserts:
                if 0 <= idx <= len(text):
                    text = text[:idx] + tag + text[idx:]
        
        text = text.replace("\uE000", "&amp;").replace("\uE001", "&lt;").replace("\uE002", "&gt;")

        if p_type == "H3": html_out.append(f"<h2>{text}</h2>")
        elif p_type == "H4": html_out.append(f"<h3>{text}</h3>")
        elif p_type == "BQ": html_out.append(f"<blockquote>{text}</blockquote>")
        elif p_type == "PRE": html_out.append(f"<pre>{text}</pre>")
        elif p_type == "ULI": html_out.append(f"<li>{text}</li>")
        elif p_type == "OLI": html_out.append(f"<li>{text}</li>") 
        else: html_out.append(f"<p>{text}</p>")

    html_out.append("</body></html>")
    
    with open(out_file, 'w', encoding='utf-8') as f:
        f.write("\n".join(html_out))
        
    print(f"[+] Successfully transformed! Restored HTML accurate data at:")
    print(f"    {os.path.abspath(out_file)}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Medium JSON to HTML Renderer")
    parser.add_argument("json_file", help="Path to GraphQL JSON dump")
    parser.add_argument("--no-images", action="store_true", help="Skip downloading images offline")
    parser.add_argument("--raw", action="store_true", help="Download raw basic HTML without dark mode and Lit components")
    args = parser.parse_args()
    
    render_json_to_html(args.json_file, download_images=not args.no_images, raw_mode=args.raw)
