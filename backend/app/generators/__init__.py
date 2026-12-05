"""Generator registry. Import every generator module here so its @register calls run."""
from . import climat, common, denombrement, forces, litteral, litteral_ts, oral, pythagore, vocab, wort  # noqa: F401
from .base import GENERATORS, GenContext, Generated

__all__ = ["GENERATORS", "GenContext", "Generated"]
