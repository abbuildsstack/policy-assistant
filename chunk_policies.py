from load_docs import load_docs

def make_chunk(filename, title, heading, lines):
    body = "\n".join(lines).strip()
    return {
        "source": filename,
        "doc_id": filename.removesuffix(".md"),
        "section": heading,
        "number": heading.split(".")[0],
        "body": body,
        "text": title + " - " + heading + "\n" + body,
    }

def chunk_policy(filename, text):
    chunks = []
    title = ''
    heading = ''
    lines = []

    for line in text.splitlines():
        if line.startswith("## "):
            if heading and lines:
                chunks.append(make_chunk(filename, title, heading, lines))
            heading = line[3:].strip()
            lines = []
        elif line.startswith('# '):
            title = line[2:].strip()
        else:
            lines.append(line)

    if heading and lines:
        chunks.append(make_chunk(filename, title, heading, lines))
    return chunks

if __name__ == '__main__':
    all_chunks = []
    for name, text in load_docs().items():
        all_chunks.extend(chunk_policy(name, text))
    print(len(all_chunks), 'chunks')
    print(all_chunks[5])