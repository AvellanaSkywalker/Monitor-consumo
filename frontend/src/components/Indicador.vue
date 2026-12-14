<script setup>
defineProps({
  titulo: String,
  valor: [String, Number],
  unidad: String
})
</script>

<template>
  <div>
    <span>{{ titulo }}</span>
    <strong>{{ valor }} <small v-if="unidad">{{ unidad }}</small></strong>
  </div>
</template>
