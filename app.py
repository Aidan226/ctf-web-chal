import os
import random
import string
from flask import Flask, Response

app = Flask(__name__)

# Real flag (36 chars = 288 bits). Set via environment variable in production!
REAL_FLAG = os.environ.get("FLAG", "CTF{al1gnm3nt_st3g0_1s_v3ry_sn34ky!}")
assert len(REAL_FLAG) == 36, "Flag must be 36 characters"

FAKE_FLAGS = [
    (45,  "CTF{n0t_th1s_0n3_k33p_l00k1ng}"),
    (115, "CTF{f4k3_fl4g_d0_n0t_subm1t_th1s}"),
    (185, "CTF{y0u_f3ll_f0r_th3_d3c0y_t3xt}"),
    (240, "CTF{cl0s3_but_st1ll_a_f4k3_fl4g}")
]

BASE_TEXT = "Flag is not here"
TOTAL_LINES = 288

def rand_class():
    return "c_" + "".join(random.choices(string.ascii_lowercase + string.digits, k=6))

@app.route("/")
def index():
    binary_bits = "".join(format(ord(c), "08b") for c in REAL_FLAG)
    
    # Generate 288 unique random CSS class names per request so static grep fails
    class_names = [rand_class() for _ in range(TOTAL_LINES)]
    css_rules = []
    
    valid_positions = [idx for idx, ch in enumerate(BASE_TEXT) if ch != " "]
    mutations = {}
    for start_line, fake_str in FAKE_FLAGS:
        for offset, fake_char in enumerate(fake_str):
            if start_line + offset < TOTAL_LINES:
                mutations[start_line + offset] = (
                    valid_positions[offset % len(valid_positions)],
                    fake_char,
                )

    html_lines = []
    for i in range(TOTAL_LINES):
        cls = class_names[i]
        bit = binary_bits[i]
        
        # Bit 1 gets 1px indent & text-align: start; Bit 0 gets 0px & text-align: left
        if bit == "1":
            css_rules.append(f".{cls} {{ text-align: start; padding-left: 1px; }}")
        else:
            css_rules.append(f".{cls} {{ text-align: left; padding-left: 0px; }}")

        chars = list(BASE_TEXT)
        if i in mutations:
            pos, fake_char = mutations[i]
            chars[pos] = fake_char

        html_lines.append(f'<div class="line {cls}">{"".join(chars)}</div>')

    # Shuffle CSS rules so source order doesn't leak bit order
    random.shuffle(css_rules)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Flag is not here</title>
    <style>
        body {{
            background-color: #0d1117;
            color: #c9d1d9;
            font-family: 'Courier New', Courier, monospace;
            font-size: 15px;
            margin: 16px 24px;
        }}
        .line {{
            padding: 3px 0;
            border-bottom: 1px solid #161b22;
            width: 320px;
        }}
        {chr(10).join(css_rules)}
    </style>
</head>
<body>
    <!-- 288 lines. Look closer at the alignment, not the text. -->
{chr(10).join(html_lines)}
</body>
</html>"""
    return Response(html, mimetype="text/html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
