"""Loads a fine-tuned Hugging Face model when configured and available.

Never fabricates model loading or claims a rule-based fallback is a trained model.
"""

from dataclasses import dataclass
import logging
from pathlib import Path
from typing import Any, Optional

from backend.config import Settings, get_settings

logger = logging.getLogger(__name__)


@dataclass
class LoadedModelState:
    mode: str  # "fine_tuned_hf" or "demo_rule_based"
    is_trained_model: bool
    model_name: Optional[str]
    device: Optional[str]
    load_error: Optional[str] = None
    tokenizer: Any = None
    model: Any = None


class ModelLoader:
    """Singleton-style lazy loader for an Adaption fine-tuned Hugging Face checkpoint."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self.settings = settings or get_settings()
        self._state: Optional[LoadedModelState] = None

    def get_state(self) -> LoadedModelState:
        if self._state is None:
            self._state = self._load()
        return self._state

    def reload(self) -> LoadedModelState:
        self._state = self._load()
        return self._state

    def _load(self) -> LoadedModelState:
        if not self.settings.enable_hf_model:
            return LoadedModelState(
                mode="demo_rule_based",
                is_trained_model=False,
                model_name=None,
                device=None,
                load_error="ENABLE_HF_MODEL is false; running explicit demo mode fallback.",
            )

        target = self.settings.local_model_path.strip() or self.settings.model_id.strip()
        if not target:
            return LoadedModelState(
                mode="demo_rule_based",
                is_trained_model=False,
                model_name=None,
                device=None,
                load_error="No LOCAL_MODEL_PATH or MODEL_ID configured.",
            )

        if self.settings.local_model_path.strip() and not Path(target).exists():
            return LoadedModelState(
                mode="demo_rule_based",
                is_trained_model=False,
                model_name=target,
                device=None,
                load_error=f"LOCAL_MODEL_PATH does not exist: {target}",
            )

        try:
            import torch  # type: ignore
            from transformers import AutoModelForCausalLM, AutoTokenizer  # type: ignore

            device = (
                "cuda"
                if self.settings.model_device == "auto" and torch.cuda.is_available()
                else ("cpu" if self.settings.model_device == "auto" else self.settings.model_device)
            )
            token = self.settings.hf_token or None
            tokenizer = AutoTokenizer.from_pretrained(target, token=token)
            local_adapter_cfg = Path(target) / "adapter_config.json" if Path(target).exists() else None
            is_peft_adapter = bool(local_adapter_cfg and local_adapter_cfg.exists()) or (
                not Path(target).exists() and "adaption_" in target
            )
            if is_peft_adapter:
                from peft import AutoPeftModelForCausalLM  # type: ignore

                model = AutoPeftModelForCausalLM.from_pretrained(
                    target,
                    token=token,
                    torch_dtype=torch.float16 if device == "cuda" else torch.float32,
                    device_map="auto" if device == "cuda" else None,
                )
            else:
                model = AutoModelForCausalLM.from_pretrained(
                    target,
                    token=token,
                    torch_dtype=torch.float16 if device == "cuda" else torch.float32,
                    device_map="auto" if device == "cuda" else None,
                )
            if device == "cpu":
                model.to("cpu")
            model.eval()
            logger.info("Loaded fine-tuned model %s on %s", target, device)
            return LoadedModelState(
                mode="fine_tuned_hf",
                is_trained_model=True,
                model_name=target,
                device=device,
                load_error=None,
                tokenizer=tokenizer,
                model=model,
            )
        except Exception as exc:  # pragma: no cover - depends on external weights/libs
            logger.warning("Falling back to demo mode; failed to load %s: %s", target, exc)
            return LoadedModelState(
                mode="demo_rule_based",
                is_trained_model=False,
                model_name=target,
                device=None,
                load_error=str(exc),
            )
