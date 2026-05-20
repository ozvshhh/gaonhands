from __future__ import annotations

import logging
import sys


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    logger = logging.getLogger("gaon_hand.debug_ursina_window")
    logger.info("window_probe:start")

    logger.info("window_probe:import_ursina:start")
    from ursina import Entity, Text, Ursina, application, color, time, window

    logger.info("window_probe:import_ursina:done")
    logger.info("window_probe:create_app:start")
    app = Ursina(title="gaonHand - Ursina Window Probe")
    logger.info("window_probe:create_app:done")

    window.color = color.rgb(24, 28, 40)
    window.fps_counter.enabled = False
    window.entity_counter.enabled = False
    window.collider_counter.enabled = False
    window.cog_button.enabled = False
    window.exit_button.enabled = False
    logger.info("window_probe:window_configured")

    cube = Entity(
        model="cube",
        color=color.azure,
        scale=(1.4, 1.4, 1.4),
        position=(0, 0, 0),
    )
    label = Text(
        text="Ursina Window Probe\nEsc to quit\nAuto-close in 5s",
        origin=(0, 0),
        position=(0, 0.4),
        scale=1.2,
    )
    logger.info("window_probe:entities_created")

    class ProbeController(Entity):
        def __init__(self) -> None:
            super().__init__()
            self._started_at = time.time()
            self._last_logged_second = -1

        def update(self) -> None:
            elapsed = int(time.time() - self._started_at)
            if elapsed != self._last_logged_second:
                logger.info("window_probe:tick elapsed=%ss", elapsed)
                self._last_logged_second = elapsed
            cube.rotation_y += 45 * time.dt
            cube.rotation_x += 20 * time.dt
            if held_keys["escape"]:
                logger.info("window_probe:escape_pressed")
                application.quit()
                return
            if elapsed >= 5:
                logger.info("window_probe:auto_quit elapsed=%ss", elapsed)
                application.quit()

    from ursina import held_keys

    ProbeController()
    logger.info("window_probe:app_run:start")
    app.run()
    logger.info("window_probe:app_run:done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
