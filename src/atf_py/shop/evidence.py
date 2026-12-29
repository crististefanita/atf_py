"""Shop checkpoints with the original stage kept on consolidated comparisons."""

from collections.abc import Callable, Sequence
from dataclasses import replace
from math import floor

from ..api import Exchange
from ..core import Comparison
from ..ui import NetworkValidation, Observation, Ui
from . import contracts as rules
from .controls import CONTROLS as BY


def control_name(control: str) -> str:
    return control.lower().replace("_", " ")


def rendered(control: str, state: Observation) -> Comparison:
    width, height = state.width, state.height
    return rules.match(
        f"Rendered · {control_name(control)}",
        "count >= 1 and area > 0",
        f"count={state.count}; area={floor(width + 0.5)}x{floor(height + 0.5)}",
        state.visible and state.count > 0 and width > 0 and height > 0,
    )


class ShopEvidence:
    def __init__(self, ui: Ui, unified: bool) -> None:
        self.ui = ui
        self._unified = unified
        self._pending: list[Comparison] = []
        self._terminal = False

    def observe(self, control: str) -> Observation:
        return self.ui.observe(BY[control])

    def ready(self, control: str) -> Observation:
        return self.ui.wait(
            f"{control_name(control)} appears",
            lambda: self.observe(control),
            lambda state: state.visible,
        )

    def controls(self, names: Sequence[str], interactive: Sequence[str] = ()) -> list[Comparison]:
        boxes: list[Comparison] = []
        usable: list[Comparison] = []
        for control in names:
            state = self.observe(control)
            boxes.append(rendered(control, state))
            if control in interactive:
                usable.append(
                    rules.match(
                        f"Interactive · {control_name(control)}",
                        "visible and enabled",
                        f"visible={str(state.visible).lower()}; enabled={str(state.enabled).lower()}",
                        state.visible and state.enabled,
                    )
                )
        return boxes + usable

    def checkpoint(
        self,
        title: str,
        rows: list[Comparison],
        network: Sequence[NetworkValidation] = (),
    ) -> None:
        if not self._unified:
            self.ui.validate(title, rows, network)
            return
        if network:
            raise ValueError("A consolidated UI-only case cannot publish API validation.")
        self._pending.extend(replace(row, name=f"{title} · {row.name}") for row in rows)
        if any(not row.passed for row in rows):
            self._publish("Purchase flow interrupted")

    def finish(self) -> None:
        if self._unified and not self._terminal:
            self._publish("Complete guest purchase flow")

    def interrupted(self, primary: Exception) -> None:
        if not self._unified or self._terminal or not self._pending:
            return
        self._pending.append(
            Comparison(
                "Purchase completion",
                "complete journey",
                "interrupted before completion",
                False,
            )
        )
        try:
            self._publish("Purchase flow interrupted")
        # A failed audit must preserve the original error.
        except Exception as diagnostic:
            if diagnostic is not primary:
                primary.add_note(f"{type(diagnostic).__name__}: {diagnostic}")
                for note in getattr(diagnostic, "__notes__", ()):
                    primary.add_note(note)
                if diagnostic.__cause__ is not None:
                    cause = diagnostic.__cause__
                    primary.add_note(f"{type(cause).__name__}: {cause}")

    def _publish(self, title: str) -> None:
        self._terminal = True
        self.ui.validate(title, self._pending)

    def fill(self, control: str, value: str) -> None:
        self.ui.fill(f"Enter {control_name(control)}", BY[control], value)

    def click(self, control: str, title: str) -> None:
        self.ui.click(title, BY[control])

    def marker(self) -> int:
        return self.ui.browser.traffic_marker()

    def network(
        self,
        marker: int,
        name: str,
        predicate: Callable[[Exchange], bool],
        unique: bool = False,
    ) -> Exchange:
        rows = self.ui.wait(
            name,
            lambda: [row for row in self.ui.browser.traffic_since(marker) if predicate(row)],
            bool,
        )
        if unique and len(rows) != 1:
            raise AssertionError(f"Expected exactly one original browser mutation for {name}.")
        return rows[0]

    def settle_address(self, fields: Sequence[str]) -> None:
        self.ui.wait(
            "Address lookup populates fields",
            lambda: all(self.observe(name).value.strip() for name in fields),
            bool,
        )
