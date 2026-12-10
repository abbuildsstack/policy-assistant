from pathlib import Path

def load_docs(folder='policies'):
    policies = {}
    for path in sorted(Path(folder).glob('*.md')):
        if path.is_file():
            policies[path.name] = path.read_text(encoding='utf-8')
    return policies

if __name__ == "__main__":
    policies = load_docs()
    print(len(policies), 'files loaded')
    for name, text in policies.items():
        print(name, len(text))