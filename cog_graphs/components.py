import os
from typing import Optional

import anyio
from pydantic_ai import Agent, BinaryContent
from pydantic_ai.models.openai import OpenAIModel
from pydantic_ai.providers.openai import OpenAIProvider

import networkx
import json

# Saved as env variable in fastapi cloud
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY is not set. Provide it via .env or environment.")

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5")

_agent: Optional[Agent] = None


def get_agent() -> Agent:
    global _agent
    if _agent is None:
        provider = OpenAIProvider(api_key=OPENAI_API_KEY)
        model = OpenAIModel(model_name=OPENAI_MODEL, provider=provider)
        _agent = Agent(model)
    return _agent

def json_to_networkx(graph_json: str | dict) -> networkx.DiGraph:
    """
    Convert graph JSON to a NetworkX DiGraph.

    Supported formats:
    - Wrapped payload:
      {"graph_json": {"directed": true, "nodes": [...], "edges": [...]}}
    - Raw graph object:
      {"directed": true, "nodes": [...], "edges": [...]}
    """
    if isinstance(graph_json, str):
        payload = json.loads(graph_json)
    elif isinstance(graph_json, dict):
        payload = graph_json
    else:
        raise TypeError("graph_json must be a JSON string or dict")

    # Accept both wrapped and unwrapped graph structures
    graph_dict = payload.get("graph_json", payload)
    if not isinstance(graph_dict, dict):
        raise ValueError("Invalid graph payload: expected object under 'graph_json'")

    graph = networkx.DiGraph()

    # Optional graph-level metadata from NetworkX node-link format
    graph_attrs = graph_dict.get("graph", {})
    if isinstance(graph_attrs, dict):
        graph.graph.update(graph_attrs)

    for node in graph_dict.get("nodes", []):
        if not isinstance(node, dict) or "id" not in node:
            continue
        node_id = node["id"]
        attrs = {k: v for k, v in node.items() if k != "id"}
        graph.add_node(node_id, **attrs)

    for edge in graph_dict.get("edges", []):
        if not isinstance(edge, dict):
            continue
        source = edge.get("source")
        target = edge.get("target")
        if source is None or target is None:
            continue
        attrs = {k: v for k, v in edge.items() if k not in ("source", "target")}
        graph.add_edge(source, target, **attrs)

    return graph


# ------------ Modules ------------

# In Godot, these are defined in popup_window.gd together with properties for PopupWindow.


def desc_to_img(text: str) -> str:
    image = text + "image"
    return image


async def img_to_desc(img_path: str) -> str:
    async with await anyio.open_file(img_path, "rb") as f:
        data = await f.read()
    # with open(img_path, "rb") as f:
    #     data = f.read()
    result = await get_agent().run(
        [
            "Describe this image",
            BinaryContent(data=data, media_type="image/png"),
        ]
    )
    return result.output

def desc_to_adesc(text: str) -> str:
    action = ""
    return action

modules = {
    "ItD": ("Image to Description", "str", "img", desc_to_img),
    "DtI": ("Description to Image", "img", "str", img_to_desc),
    "DtAD": ("Description to Action Description", "str", "str", desc_to_adesc)
}
