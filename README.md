# dv-pulse

极简零依赖 Python 状态页，用来跑在 DeployVera 免费容器（0.5 vCPU / 512 MB / 2 GB）上。

## 接口

| 路径 | 说明 |
|---|---|
| `/` | HTML 状态页（主机名、启动时间、运行时长、进程内存、请求数） |
| `/healthz` | `{"ok": true}`，健康检查 |
| `/api/info` | 同上数据的 JSON |

## 构建/运行

```bash
docker build -t dv-pulse .
docker run --rm -p 3000:3000 dv-pulse
```

DeployVera 设置：构建方式 Dockerfile，端口 3000，访问模式 Public。
