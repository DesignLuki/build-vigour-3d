# 模型与业务对象的交接

先确认最小操作对象以及谁负责核实设备与测点 ID。区分空间对象、模型交互根、设备和测点，保留房间所属关系。显示名称可重名或变更。仅为需要联动的对象建映射。涉及冻结计划时，将 layoutHash 与归档计划的实际 hash 比对；核对 sceneId 或其明确登记的空间父对象确实存在于该计划。结构检查命令不读取布局文件，这一项由交接方结合空间台账验证。资产版本用交付 GLB 文件的 SHA-256；有已冻结布局时另记 layoutHash。示例字段如下，替换示例值后执行校验。

```json
{
  "schemaVersion": 1,
  "assetSha256": "<交付 GLB 的 64 位小写十六进制 SHA-256>",
  "bindings": [
    {"sceneId":"room-1/pump-1","rootId":"pump-root","deviceId":"asset-17"},
    {"sceneId":"room-1/meter-2","rootId":"meter-root","deviceId":null,"pendingReason":"等待台账确认"}
  ]
}
```

在交付 GLB 的交互根写入稳定的 glTF node.extras.interactionId，值等于 rootId。已有模型若使用其他元数据，用宿主适配器将已核实的选择器映射到加载后的 userData.interactionId，保留原 GLB，并在宿主中验证。随包命令用于已经带有该 extras 的 GLB。多网格设备绑定共同根；不同可操作零件需要不同粒度时在项目约定设备与部件组合键。装饰、背景与未绑定实例从拾取列表排除。实例化业务设备时由宿主用 instanceId 映射回稳定 ID，逐实例实测；通用根映射用于普通节点。

从本 skill 根执行（Node 22+）：
```sh
node scripts/check-bindings.mjs delivery.glb bindings.json
```
退出 0 表示文件指纹、活动场景内的根与声明的绑定一致；2 表示仍有待映射对象；1 表示文件或映射错误。要检查缺失业务设备，另将绑定清单和项目台账核对。该结构检查不能证明设备实际身份、数据语义或渲染正确。

宿主可复制 [model-bindings.mjs](../scripts/model-bindings.mjs) 并调用 verifyAsset(manifest, glbBytes) 与 createBindings(gltf.scene, manifest)。对 Raycaster 返回的网格调用 fromHit(hit.object)，同一根下的子网格共享绑定；对告警的设备 ID 调用 rootForDevice(id)。图表和详情从宿主台账按 deviceId 取得。每次替换或压缩后重新计算指纹、复核映射并用新场景重建索引，再用已知样本从模型到读数、从告警回模型各走一次，保存设备 ID、单位、时间及结果。web crypto 在 localhost 或 HTTPS 可用。
