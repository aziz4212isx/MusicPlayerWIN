import os
from PIL import Image, ImageDraw, ImageFilter

def create_logo(output_path, size=(512, 512)):
    print("Generating logo...")
    # Create image with transparent background
    img = Image.new('RGBA', size, (0, 0, 0, 0))

    # 1. Background: Rounded Rectangle with Gradient
    # Gradient creation
    gradient = Image.new('RGBA', size, (0,0,0,0))
    g_draw = ImageDraw.Draw(gradient)
    
    # Define gradient colors (Purple to Deep Blue)
    c1 = (142, 45, 226) # Purple
    c2 = (74, 0, 224)   # Blue
    
    # Vertical Gradient
    for y in range(size[1]):
        r = int(c1[0] + (c2[0] - c1[0]) * y / size[1])
        g = int(c1[1] + (c2[1] - c1[1]) * y / size[1])
        b = int(c1[2] + (c2[2] - c1[2]) * y / size[1])
        g_draw.line([(0, y), (size[0], y)], fill=(r, g, b, 255))

    # Mask for rounded corners
    mask = Image.new('L', size, 0)
    m_draw = ImageDraw.Draw(mask)
    padding = 20
    radius = 120
    m_draw.rounded_rectangle(
        [(padding, padding), (size[0]-padding, size[1]-padding)], 
        radius=radius, 
        fill=255
    )
    
    # Apply mask to gradient
    bg = Image.composite(gradient, Image.new('RGBA', size, (0,0,0,0)), mask)
    
    # 2. Icon: Musical Note (White)
    # We'll draw a beamed pair of notes (♫) manually using shapes
    
    icon_layer = Image.new('RGBA', size, (0,0,0,0))
    i_draw = ImageDraw.Draw(icon_layer)
    
    white = (255, 255, 255, 255)
    
    # Dimensions relative to size
    w, h = size
    
    # Note heads (Ellipses)
    head_size = int(w * 0.18)
    head_y = int(h * 0.60)
    
    # Left note
    left_x = int(w * 0.25)
    # Rotate ellipse slightly for style? No, standard is fine.
    # Note heads are usually slightly tilted.
    
    def draw_tilted_ellipse(draw, xy, angle, fill):
        # Create a separate image for the ellipse, rotate it, and paste it back
        e_w = xy[2] - xy[0]
        e_h = xy[3] - xy[1]
        e_img = Image.new('RGBA', (e_w, e_h), (0,0,0,0))
        e_draw = ImageDraw.Draw(e_img)
        e_draw.ellipse([(0,0), (e_w, e_h)], fill=fill)
        rot_e = e_img.rotate(angle, expand=True, resample=Image.BICUBIC)
        
        # Paste center aligned
        cx = xy[0] + e_w//2
        cy = xy[1] + e_h//2
        px = cx - rot_e.width//2
        py = cy - rot_e.height//2
        
        icon_layer.alpha_composite(rot_e, (px, py))

    # Draw heads (tilted)
    # Left
    draw_tilted_ellipse(None, [left_x, head_y, left_x + int(head_size*1.2), head_y + head_size], 20, white)
    # Right
    right_x = int(w * 0.55)
    draw_tilted_ellipse(None, [right_x, head_y - int(h*0.05), right_x + int(head_size*1.2), head_y + head_size - int(h*0.05)], 20, white)

    # Stems (Rectangles with rounded tops/bottoms)
    stem_width = int(head_size * 0.20)
    stem_height = int(h * 0.45)
    
    # Left stem position (attached to right side of left note head)
    l_stem_x = left_x + int(head_size*1.2) - stem_width - 10
    l_stem_y_bottom = head_y + head_size//2
    l_stem_y_top = l_stem_y_bottom - stem_height
    
    i_draw.rectangle([l_stem_x, l_stem_y_top, l_stem_x + stem_width, l_stem_y_bottom], fill=white)
    
    # Right stem position
    r_stem_x = right_x + int(head_size*1.2) - stem_width - 10
    r_stem_y_bottom = head_y - int(h*0.05) + head_size//2
    r_stem_y_top = r_stem_y_bottom - stem_height
    
    i_draw.rectangle([r_stem_x, r_stem_y_top, r_stem_x + stem_width, r_stem_y_bottom], fill=white)
    
    # Beam
    beam_height = int(h * 0.12)
    beam_slope = int(h * 0.05)
    
    beam_points = [
        (l_stem_x, l_stem_y_top + 10), # Top-Left (slightly adjusted)
        (r_stem_x + stem_width, r_stem_y_top - beam_slope + 10), # Top-Right
        (r_stem_x + stem_width, r_stem_y_top - beam_slope + beam_height), # Bottom-Right
        (l_stem_x, l_stem_y_top + beam_height) # Bottom-Left
    ]
    i_draw.polygon(beam_points, fill=white)
    
    # Add subtle inner shadow/glow to the note?
    # Or maybe a play button overlay?
    # Let's add a small Play Triangle in the center/bottom area to signify "Player"
    
    # Play Button (Triangle)
    play_size = int(w * 0.25)
    play_x = int(w * 0.5)
    play_y = int(h * 0.5)
    
    # Let's put a semi-transparent circle behind the note? No, keep it clean.
    
    # Combine
    final_img = Image.alpha_composite(bg, icon_layer)
    
    # Save PNG
    final_img.save(output_path, "PNG")
    print(f"Generated logo at: {output_path}")
    
    # Save ICO
    ico_path = output_path.replace(".png", ".ico")
    # For ICO, we should resize nicely
    final_img.save(ico_path, format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    print(f"Generated icon at: {ico_path}")

if __name__ == "__main__":
    output_file = os.path.join("src", "assets", "app_icon.png")
    # Ensure dir exists
    if not os.path.exists(os.path.dirname(output_file)):
        os.makedirs(os.path.dirname(output_file))
        
    create_logo(output_file)
