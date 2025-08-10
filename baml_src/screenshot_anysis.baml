class ScreenshotAnysis {
    app string
    title string
    activity string
}

class DecisionNote {
    need_notification bool @description(#"
      如果用户走神，偏离目标的话，就设置为 true，否则为 false
    "#)
    content string
}

function Anysis(screen_shot: image) -> ScreenshotAnysis {
  client Gemini
  prompt #"
    你是一个快速的桌面环境分析器。请分析这张截图。
    识别图中的主要应用程序、窗口标题和用户的核心活动。你的分析必须非常简短，总有效字符控制在50个汉字以内

    示例输出：

    {
      "app": "VS Code", # 这里可以有多个 APP
      "title": "focus_trace_app.py",
      "activity": "正在编写Tkinter界面中的add_task函数"
    }

    {{ screen_shot }}

    {{ ctx.output_format }}
  "#
}

function Decision(content: string, target: string) -> DecisionNote {
  client Gemini
  prompt #"
    你是一个用户的目标提醒器。
    请分析用户的操作是否符合他的目标，并返回对应的输出。
    用户当前的操作是：
    {{content}}

    用户的目标是：{{target}}

    {{ctx.output_format}}
  "#
}