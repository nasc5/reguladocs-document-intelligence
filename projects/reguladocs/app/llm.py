from __future__ import annotations

import os

import httpx


async def answer_from_evidence(question: str, evidence: list[dict]) -> str | None:
    base = os.getenv("LLM_BASE_URL", "").rstrip("/")
    key = os.getenv("LLM_API_KEY", "")
    model = os.getenv("LLM_MODEL", "")
    if not (base and key and model):
        return None
    context = "\n\n".join(
        f"[Fonte: {item['filename']}, página {item['page']}]\n{item['excerpt'][:1800]}"
        for item in evidence
    )
    payload = {
        "model": model,
        "temperature": 0,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Responda em português usando exclusivamente as evidências fornecidas. "
                    "Se a evidência não sustentar a resposta, diga isso. Inclua referências "
                    "no formato [arquivo, p. N]. Não invente artigos, números ou conclusões."
                ),
            },
            {
                "role": "user",
                "content": f"Pergunta: {question}\n\nEvidências disponíveis:\n{context}",
            },
        ],
    }
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"{base}/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json=payload,
        )
        response.raise_for_status()
        data = response.json()
    return data["choices"][0]["message"]["content"].strip()
