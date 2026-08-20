import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";

import { App } from "./App";

afterEach(cleanup);

test("renders the six production workbench areas", () => {
  render(<App />);

  for (const label of [
    "项目总览",
    "小说编辑器",
    "剧本与分镜",
    "角色与场景资产",
    "制作运行台",
    "成本与设置",
  ]) {
    expect(screen.getByRole("button", { name: label })).toBeInTheDocument();
  }
});

test("shows three explicit human approval gates and budget status", () => {
  render(<App />);

  expect(screen.getByText("Gate A · 故事剧本")).toBeInTheDocument();
  expect(screen.getByText("Gate B · 视觉分镜")).toBeInTheDocument();
  expect(screen.getByText("Gate C · 粗剪成片")).toBeInTheDocument();
  expect(screen.getByText("¥ 462 / ¥ 1,000")).toBeInTheDocument();
  expect(screen.getByRole("progressbar", { name: "单集预算" })).toHaveAttribute(
    "aria-valuenow",
    "46",
  );
});

test("identifies both anime and live-action production modes", () => {
  render(<App />);

  expect(screen.getByText("动漫模板")).toBeInTheDocument();
  expect(screen.getByText("真人模板")).toBeInTheDocument();
});
