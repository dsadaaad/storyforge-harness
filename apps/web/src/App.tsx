import { useState } from "react";


const navigation = [
  ["项目总览", "总"],
  ["小说编辑器", "文"],
  ["剧本与分镜", "镜"],
  ["角色与场景资产", "资"],
  ["制作运行台", "制"],
  ["成本与设置", "设"],
] as const;

const gates = [
  { title: "Gate A · 故事剧本", meta: "已批准 · 22:14", state: "done" },
  { title: "Gate B · 视觉分镜", meta: "等待你的确认", state: "active" },
  { title: "Gate C · 粗剪成片", meta: "尚未开始", state: "waiting" },
] as const;


export function App() {
  const [active, setActive] = useState("项目总览");

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-mark" aria-label="StoryForge">
          <span>SF</span>
        </div>
        <nav aria-label="工作台导航">
          {navigation.map(([label, glyph]) => (
            <button
              className={active === label ? "nav-item active" : "nav-item"}
              key={label}
              onClick={() => setActive(label)}
              type="button"
              aria-label={label}
              title={label}
            >
              <span aria-hidden="true">{glyph}</span>
            </button>
          ))}
        </nav>
        <div className="local-status">
          <span className="status-dot" />
          本地运行
        </div>
      </aside>

      <div className="workspace">
        <header className="topbar">
          <div>
            <p className="eyebrow">STORYFORGE / PROJECT 01</p>
            <h1>《归航者》第一集</h1>
          </div>
          <div className="topbar-actions">
            <span className="save-state">已保存于本机</span>
            <button className="quiet-button" type="button">导出生产包</button>
          </div>
        </header>

        <main>
          <section className="hero-grid" aria-label="项目总览">
            <article className="hero-card">
              <div className="hero-copy">
                <p className="section-kicker">当前阶段 / PRE-PRODUCTION</p>
                <h2>把故事的骨架，变成可拍摄的镜头。</h2>
                <p>
                  剧本已经锁定。现在检查角色造型与 84 个镜头的视觉连续性，批准后才会产生视频费用。
                </p>
                <div className="hero-actions">
                  <button className="primary-button" type="button">审阅 Gate B</button>
                  <button className="text-button" type="button">打开动画板 →</button>
                </div>
              </div>
              <div className="frame-preview" aria-label="当前分镜预览">
                <div className="frame-number">SHOT 024</div>
                <div className="horizon" />
                <div className="subject subject-one" />
                <div className="subject subject-two" />
                <p>雨夜站台 · 35mm · 缓慢推进</p>
              </div>
            </article>

            <article className="budget-card">
              <div className="card-heading">
                <span>本集预算</span>
                <span className="budget-state">安全</span>
              </div>
              <strong>¥ 462 / ¥ 1,000</strong>
              <div
                className="budget-progress"
                role="progressbar"
                aria-label="单集预算"
                aria-valuemin={0}
                aria-valuemax={100}
                aria-valuenow={46}
              >
                <span style={{ width: "46.2%" }} />
              </div>
              <dl className="budget-breakdown">
                <div><dt>图像与角色</dt><dd>¥ 96</dd></div>
                <div><dt>视频镜头</dt><dd>¥ 284</dd></div>
                <div><dt>配音与音乐</dt><dd>¥ 82</dd></div>
              </dl>
              <p className="budget-note">达到 ¥800 时提醒，达到 ¥1,000 时自动暂停。</p>
            </article>
          </section>

          <section className="production-grid">
            <article className="panel gate-panel">
              <div className="panel-title">
                <div>
                  <p className="section-kicker">HUMAN IN THE LOOP</p>
                  <h3>三阶段人工闸门</h3>
                </div>
                <span>2 / 3 待完成</span>
              </div>
              <div className="gate-list">
                {gates.map((gate, index) => (
                  <div className={`gate-row ${gate.state}`} key={gate.title}>
                    <div className="gate-index">0{index + 1}</div>
                    <div><strong>{gate.title}</strong><p>{gate.meta}</p></div>
                    <span className="gate-marker" aria-hidden="true" />
                  </div>
                ))}
              </div>
            </article>

            <article className="panel modes-panel">
              <div className="panel-title">
                <div>
                  <p className="section-kicker">VISUAL ROUTES</p>
                  <h3>双制作模板</h3>
                </div>
              </div>
              <div className="mode-card selected">
                <div className="mode-icon anime">漫</div>
                <div><strong>动漫模板</strong><p>关键帧运镜 75% · 重点视频 25%</p></div>
                <span>当前</span>
              </div>
              <div className="mode-card">
                <div className="mode-icon live">影</div>
                <div><strong>真人模板</strong><p>生成视频 75% · 补充运镜 25%</p></div>
                <button type="button">切换</button>
              </div>
            </article>

            <article className="panel run-panel">
              <div className="panel-title">
                <div>
                  <p className="section-kicker">DURABLE RUN</p>
                  <h3>制作运行台</h3>
                </div>
                <span className="run-id">RUN 8F2A</span>
              </div>
              <div className="run-row"><span className="check">✓</span><div><strong>故事与单集剧本</strong><p>8 个节点 · 已持久化</p></div><time>03:42</time></div>
              <div className="run-row running"><span className="spinner" /><div><strong>角色与场景定稿</strong><p>正在校验参考一致性</p></div><time>68%</time></div>
              <div className="run-row muted"><span>·</span><div><strong>镜头生成与粗剪</strong><p>等待 Gate B 批准</p></div><time>—</time></div>
            </article>
          </section>
        </main>
      </div>
    </div>
  );
}
