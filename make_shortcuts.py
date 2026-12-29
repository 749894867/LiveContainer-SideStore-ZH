#!/usr/bin/env python3
"""Build portable Apple Shortcuts from scratch. No library, VPN or account access."""
from argparse import ArgumentParser
from pathlib import Path
import plistlib
import subprocess
from tempfile import TemporaryDirectory
import uuid


def key(name):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "https://example.org/lc-zh/1/" + name)).upper()


def action(name, kind, **params):
    return {"WFWorkflowActionIdentifier": kind if kind.startswith("com.") else "is.workflow.actions." + kind,
            "WFWorkflowActionParameters": {"UUID": key(name), **params}}


def vpn_question(index, text):
    # Keep a non-nil, empty configuration for the import picker. Never put a real profile here.
    empty = dict(serverAddress="", title="VPN", identifier=str(uuid.UUID(int=0)),
                 appDescriptor=dict(BundleIdentifier="", Name="", TeamIdentifier=""),
                 connected=False, onDemandEnabled=False)
    return dict(ActionIndex=index, Category="Parameter", ParameterKey="WFVPN",
                DefaultValue=empty, Text=text)


def workflow(actions, questions):
    return dict(WFWorkflowActions=actions, WFWorkflowClientVersion="2605.0.5",
                WFWorkflowMinimumClientVersion=900, WFWorkflowMinimumClientVersionString="900",
                WFWorkflowIcon=dict(WFWorkflowIconStartColor=4282601983, WFWorkflowIconGlyphNumber=59511),
                WFWorkflowHasOutputFallback=False, WFWorkflowImportQuestions=questions,
                WFWorkflowTypes=[], WFWorkflowInputContentItemClasses=[], WFWorkflowOutputContentItemClasses=[])


def templates():
    group = key("wifi-condition")
    ssid = dict(Type="Variable", Variable=dict(WFSerializationType="WFTextTokenAttachment",
                Value=dict(Type="ActionOutput", OutputUUID=key("wifi"), OutputName="Network Details")))
    app = dict(ActionRequiresAppInstallation=True, AppIntentIdentifier="RefreshAllIntent",
               BundleIdentifier="com.kdt.livecontainer", Name="LiveContainer")
    choose = "请选择续签专用的本地 VPN（例如 WireGuard 中的 SideStore）。"
    restore = "请选择要恢复的日常 VPN。没有日常 VPN 时请按文档把这个动作改为断开续签隧道。"
    primary = [
        action("intro", "comment", WFCommentActionText="仅限 Wi-Fi。先选好两处 VPN 并核对 LiveContainer 续签动作，再设置定时。网络名称只在本机用于判断是否连接。"),
        action("wifi", "getwifi", WFNetworkDetailsNetwork="Wi-Fi", WFWiFiDetail="Network Name"),
        action("if", "conditional", GroupingIdentifier=group, WFControlFlowMode=0, WFCondition=100, WFInput=ssid),
        action("connect", "vpn.set", WFVPNOperation="Connect"),
        action("ready", "delay", WFDelayTime=5),
        action("refresh", "com.kdt.livecontainer.RefreshAllIntent", AppIntentDescriptor=app, ShowWhenRun=False),
        action("reconnect", "vpn.set", WFVPNOperation="Connect"),
        action("end", "conditional", GroupingIdentifier=group, WFControlFlowMode=2),
    ]
    recovery = [
        action("note", "comment", WFCommentActionText="可选。运行时会直接切到指定的日常 VPN，不判断 Wi-Fi 或上一次续签结果。"),
        action("recover", "vpn.set", WFVPNOperation="Connect"),
    ]
    return {"WiFi-Refresh": workflow(primary, [vpn_question(3, choose), vpn_question(6, restore)]),
            "Restore-VPN": workflow(recovery, [vpn_question(1, restore)])}


def validate(name, template):
    actions = template["WFWorkflowActions"]
    questions = template["WFWorkflowImportQuestions"]
    assert all("WFVPN" not in a["WFWorkflowActionParameters"] for a in actions)
    assert [q["ActionIndex"] for q in questions] == [
        i for i, a in enumerate(actions) if a["WFWorkflowActionIdentifier"] == "is.workflow.actions.vpn.set"]
    for q in questions:
        assert q["DefaultValue"]["identifier"] == str(uuid.UUID(int=0))
        assert not q["DefaultValue"]["serverAddress"] and not any(q["DefaultValue"]["appDescriptor"].values())
    if name == "WiFi-Refresh":
        params = [a["WFWorkflowActionParameters"] for a in actions]
        assert params[2]["WFCondition"] == 100 and params[2]["GroupingIdentifier"] == params[-1]["GroupingIdentifier"]
        assert params[2]["WFInput"]["Variable"]["Value"]["OutputUUID"] == params[1]["UUID"]
        assert params[4]["WFDelayTime"] == 5 and params[5]["ShowWhenRun"] is False
        assert params[5]["AppIntentDescriptor"]["AppIntentIdentifier"] == "RefreshAllIntent"


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("generated"))
    parser.add_argument("--sign", action="store_true", help="macOS only. Apple receives the generic templates for validation.")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    for name, template in templates().items():
        validate(name, template)
        path = args.out / (name + ".plist")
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
