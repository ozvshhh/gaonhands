from __future__ import annotations

import logging

from gaon_hand.config.runtime import configure_runtime

configure_runtime()

from gaon_hand.game.ver4_volleyball import Ver4VolleyballGame


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    game = Ver4VolleyballGame()
    game.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
