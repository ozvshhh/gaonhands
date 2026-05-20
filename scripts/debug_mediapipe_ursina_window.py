from __future__ import annotations

import logging


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    logger = logging.getLogger("gaon_hand.debug_mediapipe_ursina_window")
    logger.info("mp_window_probe:start")

    logger.info("mp_window_probe:import_tracker:start")
    from gaon_hand.tracking.hand_tracker import MediaPipeHandTracker

    logger.info("mp_window_probe:import_tracker:done")
    logger.info("mp_window_probe:create_tracker:start")
    tracker = MediaPipeHandTracker(max_num_hands=2)
    logger.info("mp_window_probe:create_tracker:done tracker=%s", type(tracker).__name__)

    logger.info("mp_window_probe:import_ursina:start")
    from ursina import Entity, Text, Ursina, application, color, held_keys, time, window

    logger.info("mp_window_probe:import_ursina:done")
    logger.info("mp_window_probe:create_app:start")
    app = Ursina(title="gaonHand - MediaPipe Ursina Probe")
    logger.info("mp_window_probe:create_app:done")

    window.color = color.rgb(24, 28, 40)
    window.fps_counter.enabled = False
    window.entity_counter.enabled = False
    window.collider_counter.enabled = False
    window.cog_button.enabled = False
    window.exit_button.enabled = False
    logger.info("mp_window_probe:window_configured")

    cube = Entity(
        model="cube",
        color=color.azure,
        scale=(1.4, 1.4, 1.4),
        position=(0, 0, 0),
    )
    label = Text(
        text="MediaPipe + Ursina Probe\nEsc to quit\nAuto-close in 5s",
        origin=(0, 0),
        position=(0, 0.4),
        scale=1.2,
    )
    logger.info("mp_window_probe:entities_created")

    class ProbeController(Entity):
        def __init__(self) -> None:
            super().__init__()
            self._started_at = time.time()
            self._last_logged_second = -1

        def update(self) -> None:
            elapsed = int(time.time() - self._started_at)
            if elapsed != self._last_logged_second:
                logger.info("mp_window_probe:tick elapsed=%ss", elapsed)
                self._last_logged_second = elapsed
            cube.rotation_y += 45 * time.dt
            cube.rotation_x += 20 * time.dt
            if held_keys["escape"]:
                logger.info("mp_window_probe:escape_pressed")
                application.quit()
                return
            if elapsed >= 5:
                logger.info("mp_window_probe:auto_quit elapsed=%ss", elapsed)
                application.quit()

    ProbeController()
    logger.info("mp_window_probe:app_run:start")
    app.run()
    logger.info("mp_window_probe:app_run:done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
