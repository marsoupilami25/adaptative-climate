"""Interface module, no logic: exposes the config flow of config/flows (ARCHITECTURE ARCH-20)."""

from .config.flows.config_flow import AdaptativeClimateConfigFlow

__all__ = ["AdaptativeClimateConfigFlow"]
