"""Shared navigation for the room and general options flows."""

from functools import wraps

import voluptuous as vol
from homeassistant.core import callback


def navigable(cls):
    # HA sends a form to its own step handler. Intercept return before it
    # can reach *any* write path, including the final confirmation.
    def wrap(handler):
        @wraps(handler)
        async def submit(self, user_input=None):
            if isinstance(user_input, dict) and user_input.pop("go_back", False):
                self.supply_only = False
                return await getattr(self, "async_step_" + self.current_menu)()
            # HA validates required inputs before invoking a step. Keep blank
            # required fields returnable, then check them on normal submission.
            if (
                isinstance(user_input, dict)
                and getattr(self, "_required_step", None) == handler.__name__
                and any(k not in user_input for k in self._required_fields)
            ):
                return {**self._current_form, "errors": {"base": "required_fields"}}
            return await handler(self, user_input)

        return submit

    for name in dir(cls):
        if name.startswith("async_step_") and name not in (
            "async_step_init",
            "async_step_back",
        ):
            setattr(cls, name, wrap(getattr(cls, name)))
    return cls


class Navigation:
    current_menu = "init"

    @callback
    def async_show_menu(
        self, *, step_id, menu_options, description_placeholders=None, **kwargs
    ):
        self.current_menu = step_id
        if step_id != "init":
            menu_options = [*menu_options, "back"]
        return super().async_show_menu(
            step_id=step_id,
            menu_options=menu_options,
            description_placeholders={
                **(description_placeholders or {}),
                "entry_label": self.config_entry.title,
            },
            **kwargs,
        )

    @callback
    def async_show_form(self, *, data_schema, description_placeholders=None, **kwargs):
        fields = {}
        required = []
        for field, validator in data_schema.schema.items():
            if isinstance(field, vol.Required) and field.default is vol.UNDEFINED:
                required.append(field.schema)
                field = vol.Optional(field.schema, description=field.description)
            fields[field] = validator
        fields[vol.Optional("go_back")] = bool
        schema = vol.Schema(fields)
        self._required_step = "async_step_" + kwargs["step_id"]
        self._required_fields = required
        self._current_form = super().async_show_form(
            data_schema=schema,
            description_placeholders={
                **(description_placeholders or {}),
                "entry_label": self.config_entry.title,
            },
            **kwargs,
        )

        return self._current_form

    async def async_step_back(self, user_input=None):
        if self.current_menu == "shared":
            self.current_menu = "init"
            return await self.async_step_methods()
        return await self.async_step_init()
