"""Legacy import path for the canonical Graph Engine model.

The three classes are defined exactly once in graph_engine.model.semantic_graph.
The historical imports below remain available, including incidental stdlib names
previously visible through this module. No wrapper or subclass is introduced.
"""
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from graph_engine.model.semantic_graph import SemanticNode, SemanticEdge, SemanticGraph
