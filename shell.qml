// Radio Atlas as a standalone application.
//
// The plugin build handed its FloatingWindow to Omarchy's shell, which owned the
// open/close state. Here the process owns that window: this config is the app's
// entry point, the panel opens it on start, and closing it ends the process
// (RadioAtlas.dismiss() quits) instead of leaving an invisible app behind.
import QtQuick
import Quickshell
import Quickshell.Hyprland
import Quickshell.Io

ShellRoot {
  id: app

  IpcHandler {
    target: "radio-atlas"

    // A second launch asks the window that already exists to come forward
    // rather than opening a second atlas.
    function raise(): void {
      Hyprland.dispatch("focuswindow title:^(Radio Atlas)$")
    }

    function quit(): void {
      atlas.dismiss()
    }

    // One JSON line of what the window is showing, so the app can be checked
    // (and driven) without looking at a screen.
    function status(): string {
      return JSON.stringify({
        window: atlas.opened,
        visible: atlas.window.visible,
        mapped: atlas.window.backingWindowVisible,
        mode: atlas.mode,
        worldStations: atlas.worldStations.length,
        listedStations: atlas.displayStations.length,
        favorites: atlas.favorites.length,
        playerRunning: atlas.playerRunning,
        playerPaused: atlas.playerPaused,
        playingStation: atlas.playingStationName
      })
    }
  }

  RadioAtlas {
    id: atlas
    Component.onCompleted: atlas.open("{}")
  }
}
