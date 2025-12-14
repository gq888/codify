<template>
  <div class="iframe-page">
    <iframe src="http://8.213.146.118/" frameborder="0" class="full-iframe"></iframe>
  </div>
</template>

<script setup>
// 这里可以添加页面特定的逻辑
</script>

<style scoped>
.iframe-page {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.full-iframe {
  width: 100%;
  height: calc(100vh - 60px); /* 减去头部高度 */
  border: none;
}
</style>