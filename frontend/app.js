const el = id => document.getElementById(id);
const put = (id, text) => { el(id).textContent = text; };
function node(tag, text, cls = "") {
  const item = document.createElement(tag);
  item.textContent = text;
  item.className = cls;
  return item;
}
async function request(path, options) {
  const res = await fetch(path, options);
  const data = await res.json();
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "请求失败，请检查输入。");
  return data;
}
function usage(id, total, available) {
  const format = value => (value / 2**30).toFixed(1);
  put(id, format(total - available) + " / " + format(total) + " GiB");
  el(id + "-bar").value = 100 * (total - available) / total;
}
async function refresh() {
  el("refresh").disabled = true;
  try {
    const data = await request("/api/status");
    const h = data.host;
    put("status", "本地服务在线");
    el("status").className = "ok";
    put("library", [data.sample ? "示例笔记" : "本地笔记", data.documents + " 份文档", data.passages + " 个片段"].join("  ·  "));
    el("examples").hidden = !data.sample;
    put("os", h.system + " " + h.release);
    put("arch", h.machine);
    put("cpus", h.logical_cpus ?? "未知");
    put("python", h.python);
    put("riscv", data.riscv ? "已检测到" : "未检测到");
    usage("ram", h.memory_total, h.memory_available);
    usage("disk", h.disk_total, h.disk_free);
    put("model", data.model ? "已配置 · " + data.model : "未配置，当前仅检索原文");
    el("generate").disabled = !data.model;
    if (!data.model) el("generate").checked = false;
  } catch (err) {
    el("status").className = "";
    put("status", "状态不可用");
    put("library", err.message);
  } finally {
    el("refresh").disabled = false;
  }
}
el("search").onsubmit = async event => {
  event.preventDefault();
  const question = el("question").value.trim();
  if (!question || el("submit").disabled) return;
  const payload = {question, generate: el("generate").checked, limit: Number(el("limit").value)};
  el("submit").disabled = true;
  el("answer").hidden = true;
  el("hits").replaceChildren();
  put("count", payload.generate ? "正在检索并等待本机模型…" : "正在检索…");
  try {
    const result = await request("/api/search", {
      method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(payload)
    });
    put("count", result.hits.length + " 个片段");
    if (!result.hits.length) el("hits").append(node("p", "未找到相关原文，试试其他关键词。", "empty"));
    result.hits.forEach((hit, i) => {
      const item = node("article", "", "hit");
      item.append(node("b", "[" + (i+1) + "]  " + hit.source + " · 第 " + hit.line + " 行"), node("p", hit.text));
      el("hits").append(item);
    });
    if (result.answer || result.warning) {
      el("answer").hidden = false;
      el("answer").replaceChildren(node("h2", result.answer ? "模型回答 · 请核对原文" : "模型提示"),
        node("p", result.answer || result.warning));
    }
  } catch (err) {
    put("count", "");
    el("hits").append(node("p", err.message, "empty"));
  } finally {
    el("submit").disabled = false;
  }
};
for (const button of document.querySelectorAll("#examples button")) {
  button.onclick = () => {
    if (el("submit").disabled) return;
    el("question").value = button.textContent;
    el("search").requestSubmit();
  };
}
el("refresh").onclick = refresh;
refresh();
