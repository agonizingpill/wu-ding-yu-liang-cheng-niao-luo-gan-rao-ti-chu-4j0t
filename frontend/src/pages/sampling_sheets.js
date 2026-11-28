        import {workspace} from '../workspace.js';
        import {el} from '../dom.js';

        const page = {
  "title": "按秤与班次开窗抽查",
  "module": "雨量窗抽查工作台",
  "caption": "抽查窗与领取状态",
  "detail": "每秤每班开一张十窗抽查单：六个最高分加四个随机盲窗，逐窗领取并登记有无鸟落。",
  "path": "/sampling_sheets/items",
  "columns": [
    {
      "name": "sheet_code",
      "label": "抽查单"
    },
    {
      "name": "gauge",
      "label": "秤架"
    },
    {
      "name": "shift",
      "label": "班次"
    },
    {
      "name": "position",
      "label": "序"
    },
    {
      "name": "window_code",
      "label": "窗号"
    },
    {
      "name": "score",
      "label": "判分"
    },
    {
      "name": "bucket",
      "label": "抽样"
    },
    {
      "name": "state",
      "label": "状态"
    },
    {
      "name": "claimed_by",
      "label": "领单人"
    },
    {
      "name": "bird_drop",
      "label": "有鸟落"
    }
  ],
  "layout": "stack",
  "view": "table",
  "actions": [
    {
      "name": "open_sheet",
      "label": "开抽查单",
      "path": "/sampling_sheets/open",
      "fields": [
        {
          "name": "gauge",
          "label": "秤架",
          "kind": "text",
          "initial": "G-SCI"
        },
        {
          "name": "shift",
          "label": "班次",
          "kind": "text",
          "initial": "2026-11-28 早班"
        },
        {
          "name": "code",
          "label": "抽查单号（可留空）",
          "kind": "text",
          "initial": "",
          "optional": true
        }
      ],
      "help": "候选不足十窗时不开单；同秤同班重复开单返回原单。",
      "roles": [
        "operator",
        "reviewer"
      ],
      "success": "已开单"
    },
    {
      "name": "claim_window",
      "label": "领取抽查窗",
      "path": "/sampling_sheets/claim",
      "fields": [
        {
          "name": "sheet_code",
          "label": "抽查单",
          "kind": "text",
          "initial": ""
        },
        {
          "name": "window_code",
          "label": "指定窗（留空自动派下一窗）",
          "kind": "text",
          "initial": "",
          "optional": true
        }
      ],
      "help": "同一窗只派给一人；已被领取的窗不能重复派单。",
      "roles": [
        "operator",
        "reviewer"
      ],
      "success": "已领取"
    },
    {
      "name": "record_bird_drop",
      "label": "登记鸟落",
      "path": "/sampling_sheets/record-bird-drop",
      "fields": [
        {
          "name": "sheet_code",
          "label": "抽查单",
          "kind": "text",
          "initial": ""
        },
        {
          "name": "window_code",
          "label": "窗号",
          "kind": "text",
          "initial": ""
        },
        {
          "name": "bird_drop",
          "label": "有鸟落",
          "kind": "bool",
          "initial": true
        }
      ],
      "help": "只能登记自己名下的窗；交班收回后补交按退回处理。",
      "roles": [
        "operator",
        "reviewer"
      ],
      "success": "已登记"
    },
    {
      "name": "handover",
      "label": "交班收回",
      "path": "/sampling_sheets/handover",
      "fields": [
        {
          "name": "sheet_code",
          "label": "抽查单（留空则按秤与班次）",
          "kind": "text",
          "initial": "",
          "optional": true
        },
        {
          "name": "gauge",
          "label": "秤架",
          "kind": "text",
          "initial": "",
          "optional": true
        },
        {
          "name": "shift",
          "label": "班次",
          "kind": "text",
          "initial": "",
          "optional": true
        }
      ],
      "help": "收回未交卷的窗供接班人领取，已交卷的窗保留。",
      "roles": [
        "operator",
        "reviewer"
      ],
      "success": "已交班"
    }
  ]
};

        export const {title} = page;
        export const key = "sampling_sheets";
        export async function render(root, role) {
          await workspace(root, role, page);

        }
