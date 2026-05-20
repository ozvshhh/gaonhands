from __future__ import annotations

import logging


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    logger = logging.getLogger("gaon_hand.debug_ursina_clear_color")
    logger.info("clear_probe:start")

    logger.info("clear_probe:import_ursina:start")
    from ursina import Entity, Text, Ursina, application, camera, color, held_keys, time, window

    logger.info("clear_probe:import_ursina:done")
    logger.info("clear_probe:create_app:start")
    app = Ursina(title="gaonHand - Clear Color Probe")
    logger.info("clear_probe:create_app:done")

    test_window_color = color.rgb(18, 24, 40)
    test_clear_color = color.rgb(18, 24, 40)

    window.color = test_window_color
    camera.clear_color = test_clear_color
    window.fps_counter.enabled = False
    window.entity_counter.enabled = False
    window.collider_counter.enabled = False
    window.cog_button.enabled = False
    window.exit_button.enabled = False
    logger.info(
        "clear_probe:colors_set window_color=%s camera_clear_color=%s",
        test_window_color,
        test_clear_color,
    )

    camera.position = (0, 0, -8)
    cube = Entity(
        model="cube",
        color=color.azure,
        scale=(1.8, 1.8, 1.8),
        position=(0, 0, 0),
    )
    label = Text(
        text="Clear Color Probe\nExpected: dark background, blue cube\nAuto-close in 8s",
        origin=(0, 0),
        position=(0, 0.42),
        scale=1.1,
        color=color.white,
    )
    logger.info("clear_probe:entities_created")

    class ProbeController(Entity):
        def __init__(self) -> None:
            super().__init__()
            self._started_at = time.time()
            self._last_logged_second = -1

        def update(self) -> None:
            elapsed = int(time.time() - self._started_at)
            if elapsed != self._last_logged_second:
                logger.info("clear_probe:tick elapsed=%ss", elapsed)
                self._last_logged_second = elapsed
            cube.rotation_y += 40 * time.dt
            cube.rotation_x += 20 * time.dt
            if held_keys["escape"]:
                logger.info("clear_probe:escape_pressed")
                application.quit()
                return
            if elapsed >= 8:
                logger.info("clear_probe:auto_quit elapsed=%ss", elapsed)
                application.quit()

    ProbeController()
    logger.info("clear_probe:app_run:start")
    app.run()
    logger.info("clear_probe:app_run:done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
