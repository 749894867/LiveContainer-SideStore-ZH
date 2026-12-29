#!/usr/bin/env python3
"""Generate the Wi-Fi refresh shortcut without reading any device settings."""
from argparse import ArgumentParser
from pathlib import Path
import plistlib
import subprocess
from tempfile import TemporaryDirectory
import uuid


def key(name):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "https://example.org/lc-zh/refresh/" + name)).upper()


def action(name, kind, **params):
    return {"WFWorkflowActionIdentifier": kind,
            "WFWorkflowActionParameters": {"UUID": key(name), **params}}


def workflow():
    group = key("wifi-condition")
    ssid = dict(Type="Variable", Variable=dict(WFSerializationType="WFTextTokenAttachment",
                Value=dict(Type="ActionOutput", OutputUUID=key("wifi"), OutputName="Network Details")))
    app = dict(ActionRequiresAppInstallation=True, AppIntentIdentifier="RefreshAllIntent",
               BundleIdentifier="com.kdt.livecontainer", Name="LiveContainer")
    actions = [
        action("wifi", "is.workflow.actions.getwifi", WFNetworkDetailsNetwork="Wi-Fi", WFWiFiDetail="Network Name"),
        action("if", "is.workflow.actions.conditional", GroupingIdentifier=group,
               WFControlFlowMode=0, WFCondition=100, WFInput=ssid),
        action("refresh", "com.kdt.livecontainer.RefreshAllIntent", AppIntentDescriptor=app, ShowWhenRun=False),
        action("end", "is.workflow.actions.conditional", GroupingIdentifier=group, WFControlFlowMode=2),
    ]
    return dict(WFWorkflowActions=actions, WFWorkflowClientVersion="2605.0.5",
                WFWorkflowMinimumClientVersion=900, WFWorkflowMinimumClientVersionString="900",
                WFWorkflowIcon=dict(WFWorkflowIconStartColor=4282601983, WFWorkflowIconGlyphNumber=59511),
                WFWorkflowHasOutputFallback=False, WFWorkflowImportQuestions=[],
                WFWorkflowTypes=[], WFWorkflowInputContentItemClasses=[], WFWorkflowOutputContentItemClasses=[])


def validate(template):
    actions = template["WFWorkflowActions"]
    assert not template["WFWorkflowImportQuestions"]
    assert [a["WFWorkflowActionIdentifier"] for a in actions] == [
        "is.workflow.actions.getwifi", "is.workflow.actions.conditional",
        "com.kdt.livecontainer.RefreshAllIntent", "is.workflow.actions.conditional"]
    params = [a["WFWorkflowActionParameters"] for a in actions]
    assert params[0]["WFNetworkDetailsNetwork"] == "Wi-Fi" and params[0]["WFWiFiDetail"] == "Network Name"
    assert params[1]["WFCondition"] == 100 and params[1]["GroupingIdentifier"] == params[-1]["GroupingIdentifier"]
    assert params[1]["WFControlFlowMode"] == 0 and params[-1]["WFControlFlowMode"] == 2
    assert params[1]["WFInput"]["Variable"]["Value"]["OutputUUID"] == params[0]["UUID"]
    assert params[2]["ShowWhenRun"] is False
    assert params[2]["AppIntentDescriptor"]["AppIntentIdentifier"] == "RefreshAllIntent"
    assert "vpn" not in str(template).lower()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("generated"))
    parser.add_argument("--sign", action="store_true", help="macOS only. Apple receives the generic template for validation.")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    template = workflow()
    validate(template)
    path = args.out / "WiFi-Refresh.plist"
    path.write_bytes(plistlib.dumps(template, sort_keys=False))
    assert plistlib.loads(path.read_bytes()) == template
    print("OK", path)
    if args.sign:
        target = path.with_suffix(".shortcut")
        if target.exists():
            raise FileExistsError(target)
        with TemporaryDirectory(dir=args.out) as temp:
            source = Path(temp) / target.name
            source.write_bytes(plistlib.dumps(template, fmt=plistlib.FMT_BINARY, sort_keys=False))
            subprocess.run(["/usr/bin/shortcuts", "sign", "--mode", "anyone", "--input", str(source),
                            "--output", str(target)], check=True)
            assert target.read_bytes().startswith(b"AEA1")
