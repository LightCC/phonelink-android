import QtQuick
import QtQuick.Layouts
import Quickshell.Io
import qs.Commons as Commons
import qs.Ui as Ui

Ui.BarWidget {
    id: root
    moduleName: "io.github.lightcc.phonelink"
    implicitWidth: button.implicitWidth
    implicitHeight: button.implicitHeight
    property var snapshot: ({available: false, code: "checking"})
    property string output: ""
    property int missedPolls: 0
    property string binaryKey: ""
    property string backendVersion: ""
    property bool pendingOpen: false
    property bool menuOpen: false
    readonly property var uiFont: Commons.Style.font
    // What the service entry in the right-click menu offers, from the latest status poll.
    readonly property string serviceAction: {
        if (snapshot.code === "missing") return "install"
        if (snapshot.code === "upgrade" || snapshot.outdated === true) return "update"
        if (snapshot.code === "stopped") return "start"
        if (snapshot.available) return "current"
        return "setup"
    }
    readonly property string versionText: {
        const installed = snapshot.version || ""
        const target = snapshot.target || ""
        if (serviceAction === "install") return strings.t("menuNotInstalled")
        if (serviceAction === "update" && installed && target) return strings.t("menuUpdateAvailable").replace("%1", installed).replace("%2", target)
        if (serviceAction === "current" && installed) return strings.t("menuUpToDate").replace("%1", installed)
        return installed ? strings.t("version") + " " + installed : ""
    }
    readonly property var setupPanel: setupLoader.item
    readonly property string helperPath: decodeURIComponent(String(Qt.resolvedUrl("plugin/bridge.py")).slice(7))
    readonly property string stateText: {
        if (!snapshot.available) return strings.t(snapshot.code || "unavailable")
        if (snapshot.state.running) return strings.t("mirroring")
        if (snapshot.state.wirelessReady) return strings.t("wirelessReady")
        if (snapshot.state.usbReady) return strings.t("usbReady")
        return strings.t("waiting")
    }
    readonly property string iconFile: snapshot.available && snapshot.state.running ? "phonelink-active.svg"
        : snapshot.available && (snapshot.state.usbReady || snapshot.state.wirelessReady) ? "phonelink.svg" : "phonelink-offline.svg"

    Commons.Translations { id: strings; directory: Qt.resolvedUrl("plugin/i18n") }

    function refresh() {
        if (request.running) return
        root.output = ""
        request.command = ["python3", root.helperPath, "status", root.binaryKey, root.backendVersion]
        request.running = true
    }
    function open() {
        if (!root.snapshot.available) { if (root.setupPanel) root.setupPanel.open(); return }
        if (request.running) { root.pendingOpen = true; return }
        root.output = ""
        request.command = ["python3", root.helperPath, "open", strings.t("noticeTitle"), strings.t("setupHint")]
        request.running = true
    }
    function toggle() { root.setupPanel.toggle() }
    function toggleMenu() {
        if (root.opened) root.setupPanel.close()
        root.menuOpen = !root.menuOpen
        if (root.menuOpen) root.refresh()
    }
    function menuAction(action) {
        root.menuOpen = false
        if (action === "open") root.open()
        else if (action === "refresh") root.refresh()
        else if (action === "service") Qt.callLater(function() { if (root.setupPanel) root.setupPanel.open() })
    }
    function close() { root.menuOpen = false; if (root.setupPanel) root.setupPanel.close() }
    function closeForPopoutSwitch() { if (root.setupPanel) root.setupPanel.closeForPopoutSwitch() }
    readonly property bool opened: root.setupPanel ? root.setupPanel.opened : false
    readonly property bool popoutSwitchClosing: root.setupPanel ? root.setupPanel.popoutSwitchClosing : false
    function injectSetup() {
        if (!root.setupPanel) return
        root.setupPanel.bar = root.bar
        root.setupPanel.anchorItem = button
        root.setupPanel.hostWidget = root
    }
    onBarChanged: injectSetup()
    Loader {
        id: setupLoader
        active: true
        source: Qt.resolvedUrl("plugin/SetupPanel.qml")
        onLoaded: { root.injectSetup(); Qt.callLater(root.injectSetup) }
        Connections { target: root.setupPanel; function onCompleted() { root.refresh() } }
    }

    Process {
        id: request
        stdout: StdioCollector { waitForEnd: true; onStreamFinished: root.output = text }
        onExited: function(exitCode) {
            let result = {available: false, code: "busy"}
            try {
                const parsed = JSON.parse(root.output)
                if (parsed && typeof parsed.available === "boolean" && typeof parsed.code === "string")
                    result = parsed
            } catch (e) {
                // Count a helper failure as a missed poll.
            }
            if (typeof result.binaryKey === "string") {
                root.binaryKey = result.binaryKey
                root.backendVersion = result.version || ""
            }
            if (result.code === "busy" || result.code === "unavailable") {
                root.missedPolls = Math.min(root.missedPolls + 1, 3)
                result.code = root.missedPolls < 3 ? "busy" : "unavailable"
            } else {
                root.missedPolls = 0
            }
            root.snapshot = result
            if (root.pendingOpen) { root.pendingOpen = false; Qt.callLater(root.open) }
        }
    }
    Timer { interval: 8000; running: true; repeat: true; triggeredOnStart: true; onTriggered: root.refresh() }
    Ui.WidgetButton {
        id: button
        anchors.fill: parent
        bar: root.bar
        text: ""
        hasVisualContent: true
        labelVisible: false
        fixedWidth: root.barSize
        tooltipText: strings.t("title") + " — " + root.stateText + "\n" + strings.t("clickHint")
        onPressed: function(code) {
            if (code === Qt.LeftButton) root.open()
            else if (code === Qt.RightButton) root.toggleMenu()
            else if (code === Qt.MiddleButton) root.refresh()
        }
        Image {
            anchors.centerIn: parent
            width: Commons.Style.space(18); height: width
            source: Qt.resolvedUrl("pkgbuild/" + root.iconFile)
            sourceSize.width: Math.ceil(width * 2); sourceSize.height: Math.ceil(height * 2)
        }
    }

    component MenuItem: Ui.Button {
        Layout.fillWidth: true
        leftAlign: true
    }
    Ui.PopupCard {
        id: menu
        anchorItem: button
        owner: root
        bar: root.bar
        open: root.menuOpen
        contentWidth: menu.fittedContentWidth(Commons.Style.space(260))
        contentHeight: menu.fittedContentHeight(menuColumn.implicitHeight)
        ColumnLayout {
            id: menuColumn
            anchors.fill: parent
            spacing: Commons.Style.space(4)
            Text {
                text: strings.t("title")
                textFormat: Text.PlainText
                color: Commons.Color.foreground
                font.family: root.uiFont.family
                font.pixelSize: root.uiFont.body
                font.bold: true
            }
            Text {
                text: root.stateText + (root.versionText ? "\n" + root.versionText : "")
                textFormat: Text.PlainText
                color: Qt.darker(Commons.Color.foreground, 1.4)
                font.family: root.uiFont.family
                font.pixelSize: root.uiFont.caption
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
                Layout.bottomMargin: Commons.Style.space(4)
            }
            MenuItem { iconText: "\uf10b"; text: strings.t("menuOpen"); onClicked: root.menuAction("open") }
            MenuItem { iconText: "\uf021"; text: strings.t("menuRefresh"); onClicked: root.menuAction("refresh") }
            Ui.PanelSeparator { Layout.fillWidth: true }
            MenuItem {
                iconText: root.serviceAction === "current" ? "\uf00c" : "\uf019"
                text: strings.t("menuService_" + root.serviceAction).replace("%1", root.snapshot.target || "")
                selected: root.serviceAction === "install" || root.serviceAction === "update"
                onClicked: root.menuAction("service")
            }
        }
    }
}
