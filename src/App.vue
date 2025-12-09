<script setup lang="ts">
import { ref, reactive } from 'vue'
import { generateDeviceList, type DeviceData } from './utils/generator'
import XlsxStyle from 'xlsx-js-style'
import { ElMessage } from 'element-plus'

// Form Data
const form = reactive({
  productId: '',
  modelName: '',
  firmwareVersion: '1.0',
  count: 10
})

// 预设数据
const presets = [
  { id: '45923595', model: 'soft-ice' },
  { id: '71550426', model: 'sys_function' },
  { id: '91542687', model: 'rb_test' },
  { id: '63990641', model: 'HT-XFX' },
  { id: '93800729', model: 'HT-G100WE' },
  { id: '48573339', model: 'HK-103PLUS' },
  { id: '91054007', model: 'HT-100Pro' },
  { id: '37600626', model: 'XK-ZBJ-M9-SY' },
  { id: '02323196', model: 'HT-101Pro' }
]

interface SuggestionItem {
  value: string
  link: string
}

// 建议查询 - 产品ID
const querySearchProductId = (queryString: string, cb: (arg: SuggestionItem[]) => void) => {
  const results = presets.map(p => ({ value: p.id, link: p.model }))
  const filtered = queryString
    ? results.filter(item => item.value.toLowerCase().includes(queryString.toLowerCase()))
    : results
  cb(filtered)
}

// 建议查询 - 型号
const querySearchModelName = (queryString: string, cb: (arg: SuggestionItem[]) => void) => {
  const results = presets.map(p => ({ value: p.model, link: p.id }))
  const filtered = queryString
    ? results.filter(item => item.value.toLowerCase().includes(queryString.toLowerCase()))
    : results
  cb(filtered)
}

// 选中处理 - 自动填充对应项
const handleSelectProductId = (item: SuggestionItem) => {
  form.modelName = item.link
}

const handleSelectModelName = (item: SuggestionItem) => {
  form.productId = item.link
}

// Generated Data
const tableData = ref<DeviceData[]>([])
const generated = ref(false)

// Generate Handler
const handleGenerate = () => {
  if (!form.productId || !form.modelName || !form.count) {
    ElMessage.warning('请补全产品ID、设备型号和数量')
    return
  }
  
  tableData.value = generateDeviceList(
    form.productId,
    form.modelName,
    form.firmwareVersion,
    form.count
  )
  generated.value = true
  ElMessage.success(`成功生成 ${tableData.value.length} 条数据`)
}

// Export Normal Excel
const exportNormalExcel = () => {
  if (tableData.value.length === 0) return

  // 1. Prepare Data
  const data = tableData.value.map(item => ({
    '产品ID': item.productId,
    '设备名称': item.deviceName,
    '设备标识': item.deviceId,
    '固件版本': item.firmwareVersion
  }))

  // 2. Create Sheet
  const ws = XlsxStyle.utils.json_to_sheet(data)
  
  // 3. Create Workbook
  const wb = XlsxStyle.utils.book_new()
  XlsxStyle.utils.book_append_sheet(wb, ws, 'Devices')
  
  // 4. Download
  const fileName = `${form.modelName}_Normal_${new Date().toISOString().split('T')[0]}.xlsx`
  XlsxStyle.writeFile(wb, fileName)
}

// Export Hummingbird Excel
const exportHummingbirdExcel = () => {
  if (tableData.value.length === 0) return

  // 1. Prepare Data (Header Row 2, Data Row 3+)
  // Columns: DeviceID, DeviceName, DeviceSn, Description, Secret
  
  // We need to construct the worksheet manually to support complex headers
  const headerTitle = ['Device Base Info', '', '', '', ''] // A1:D1 merged later
  const headers = ['DeviceID', 'DeviceName', 'DeviceSn', 'Description', 'Secret']
  
  const rows = tableData.value.map(item => [
    item.deviceId,
    item.deviceName,
    item.deviceId, // DeviceSn = DeviceId
    item.productId, // Description = ProductID
    '' // Secret = Empty
  ])
  
  // Combine all data
  const wsData = [
    headerTitle, // Row 1
    headers,     // Row 2
    ...rows      // Row 3...
  ]
  
  const ws = XlsxStyle.utils.aoa_to_sheet(wsData)

  // 2. Apply Styles & Merges
  
  // Merge A1:D1
  if (!ws['!merges']) ws['!merges'] = []
  ws['!merges'].push({ s: { r: 0, c: 0 }, e: { r: 0, c: 3 } }) // A1:D1
  
  // Style A1: Center, Bold
  const headerStyle = {
    font: { bold: true, sz: 14 },
    alignment: { horizontal: 'center', vertical: 'center' }
  }
  
  // Apply style to A1 (and B1, C1, D1 effectively covered by merge, but A1 is key)
  if (ws['A1']) ws['A1'].s = headerStyle

  // Style Row 2 (Headers)
  const colHeaderStyle = {
    font: { bold: true },
    alignment: { horizontal: 'center' },
    fill: { fgColor: { rgb: "EEEEEE" } }
  }
  
  // Apply to Row 2 Cols A-E
  const cols = ['A', 'B', 'C', 'D', 'E']
  cols.forEach(col => {
    const cell = ws[`${col}2`]
    if (cell) cell.s = colHeaderStyle
  })
  
  // Set Column Widths
  ws['!cols'] = [
    { wch: 35 }, // DeviceID
    { wch: 30 }, // DeviceName
    { wch: 35 }, // DeviceSn
    { wch: 20 }, // Description
    { wch: 15 }  // Secret
  ]

  // 3. Create Workbook
  const wb = XlsxStyle.utils.book_new()
  XlsxStyle.utils.book_append_sheet(wb, ws, 'Devices')
  
  // 4. Download
  const fileName = `${form.modelName}_Input.xlsx`
  XlsxStyle.writeFile(wb, fileName)
}

</script>

<template>
  <div class="container">
    <div class="header">
      <h1>设备ID生成工具</h1>
    </div>

    <el-card class="box-card form-card">
      <el-form :model="form" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="产品ID (Product ID)">
              <el-autocomplete
                v-model="form.productId"
                :fetch-suggestions="querySearchProductId"
                placeholder="例如: 02323196"
                @select="handleSelectProductId"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="设备型号 (Model)">
              <el-autocomplete
                  v-model="form.modelName"
                  :fetch-suggestions="querySearchModelName"
                  placeholder="例如: HT-101Pro-DW(Dicos)"
                  @select="handleSelectModelName"
                  style="width: 100%"
                />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="固件版本">
              <el-input v-model="form.firmwareVersion" placeholder="1.0" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="生成数量">
              <el-input-number v-model="form.count" :min="1" :max="500" />
            </el-form-item>
          </el-col>
        </el-row>

        <div class="actions">
          <el-button type="primary" size="large" @click="handleGenerate">生成预览 (Generate)</el-button>
          <div class="export-group" v-if="generated">
            <el-button type="success" @click="exportNormalExcel">导出常规 Excel</el-button>
            <el-button type="warning" @click="exportHummingbirdExcel">导出蜂鸟平台 Excel</el-button>
          </div>
        </div>
      </el-form>
    </el-card>

    <div class="preview-section" v-if="generated">
      <div class="preview-header">
        <h3>预览数据 (前50条 / 共 {{ tableData.length }} 条)</h3>
      </div>
      <el-table :data="tableData.slice(0, 50)" border style="width: 100%" height="500">
        <el-table-column prop="productId" label="产品ID" width="150" />

        <el-table-column prop="deviceName" label="设备名称" width="250" />
        <el-table-column prop="deviceId" label="设备标识 (Device ID)" min-width="280" />
        <el-table-column prop="firmwareVersion" label="固件版本" width="100" />
      </el-table>
    </div>
  </div>
</template>

<style scoped>
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', '微软雅黑', Arial, sans-serif;
}

.header {
  text-align: center;
  margin-bottom: 30px;
}

.header h1 {
  color: #303133;
  font-weight: 600;
}

.form-card {
  margin-bottom: 30px;
}

.actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 20px;
  border-top: 1px solid #EBEEF5;
  padding-top: 20px;
}

.export-group {
  display: flex;
  gap: 10px;
}

.preview-section {
  background: white;
  padding: 20px;
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0,0,0,0.1);
}

.preview-header {
  margin-bottom: 15px;
}

.preview-header h3 {
  margin: 0;
  color: #606266;
}
</style>
