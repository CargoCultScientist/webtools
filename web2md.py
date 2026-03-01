#!/usr/bin/env python3
"""Download a website and convert its content to markdown using LangChain."""

import argparse
import ssl
from pathlib import Path
from urllib.parse import urlparse

import httpx
from langchain_community.document_transformers import Html2TextTransformer
from langchain_core.documents import Document


def _ssl_context() -> ssl.SSLContext:
    ctx = ssl.create_default_context()
    ctx.load_default_certs()
    return ctx


def url_to_filename(url: str) -> str:
    """Derive a filename from a URL."""
    parsed = urlparse(url)
    name = parsed.netloc + parsed.path
    name = name.strip("/").replace("/", "_").replace(".", "_")
    return f"{name}.md"


def web_to_markdown(url: str) -> str:
    """Fetch a URL and return its content as markdown."""
    response = httpx.get(url, follow_redirects=True, timeout=30, verify=_ssl_context())
    response.raise_for_status()

    doc = Document(page_content=response.text, metadata={"source": url})
    transformer = Html2TextTransformer()
    md_docs = transformer.transform_documents([doc])

    return md_docs[0].page_content


def main():
    parser = argparse.ArgumentParser(description="Download a webpage and convert to markdown")
    parser.add_argument("url", help="URL to download")
    parser.add_argument("-o", "--output", help="Output file path (default: output/<url>.md)")
    parser.add_argument("--stdout", action="store_true", help="Print to stdout instead of file")
    args = parser.parse_args()

    markdown = web_to_markdown(args.url)

    if args.stdout:
        print(markdown)
    else:
        out_path = Path(args.output) if args.output else Path("output") / url_to_filename(args.url)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(markdown, encoding="utf-8")
        print(f"Saved to {out_path}")


if __name__ == "__main__":
    main()
