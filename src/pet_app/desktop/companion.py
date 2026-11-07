"""Worker preparation and GUI adoption using the existing PNG player."""
from pet_app.domain.hamster_actions import ActionController
from pet_app.domain.hamster_scheduler import HamsterScheduler
from pet_app.desktop.animation_player import AnimationPlayer
from pet_app.packages.archive import check_cancel
from pet_app.packages.companion import load_companion
from pet_app.packages.images import PreparedPet, _decode


def prepare_companion(directory, cancel=None, progress=None):
    check_cancel(cancel)
    companion = load_companion(directory)
    manifests = {"base": companion.base, **companion.clips,
                 **{"keyboard_" + name: clip for name, clip in companion.keyboard.items()}}
    prepared = {}
    for index, (name, manifest) in enumerate(manifests.items()):
        check_cancel(cancel)
        def report(value):
            if progress:
                progress(int((index + value/100)*100/len(manifests)))
        prepared[name] = PreparedPet(manifest, dict(_decode(manifest, cancel, report)))
    check_cancel(cancel)
    return companion, prepared


class CompanionPlayback:
    def __init__(self, companion, prepared):
        self.controller = ActionController(companion.durations)
        self.scheduler = HamsterScheduler()
        self.players = {}
        self.keyboard_players = {}
        try:
            for name in companion.clips:
                player = AnimationPlayer()
                player.adopt(prepared[name])
                self.players[name] = player
            for name in companion.keyboard:
                player = AnimationPlayer()
                player.adopt(prepared["keyboard_" + name])
                self.keyboard_players["keyboard_" + name] = player
        except Exception:
            self.clear()
            raise

    def clear(self):
        self.controller.cancel()
        for player in self.players.values():
            player.clear()
        self.players.clear()
        for player in self.keyboard_players.values():
            player.clear()
        self.keyboard_players.clear()
