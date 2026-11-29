import json

with open(r'C:\Users\Mehedi\.gemini\antigravity\brain\c4274e0c-6f39-4c84-828c-258b738b1ce1\.system_generated\logs\transcript.jsonl', 'r', encoding='utf-8', errors='ignore') as f:
    for line in f:
        if 'fig_4_1_exact_architecture.png' in line and 'matplotlib' in line:
            data = json.loads(line)
            # find the code
            args = data.get('toolCall', {}).get('args', {})
            cmd = args.get('CommandLine', '') or args.get('Content', '')
            if 'matplotlib' in cmd:
                with open('arch_gen_found.py', 'w', encoding='utf-8') as out:
                    out.write(cmd)
                print('Saved arch generator!')
        if 'fig_4_3_er_diagram.png' in line and 'matplotlib' in line:
            data = json.loads(line)
            args = data.get('toolCall', {}).get('args', {})
            cmd = args.get('CommandLine', '') or args.get('Content', '')
            if 'matplotlib' in cmd:
                with open('er_gen_found.py', 'w', encoding='utf-8') as out:
                    out.write(cmd)
                print('Saved er generator!')
