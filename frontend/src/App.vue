<script setup>
import { ref } from 'vue'

const msg = ref('Oráculo de Flujo de Caja')
</script>

<template>
  <div class="min-h-screen bg-gray-900 text-white flex flex-col items-center justify-center">
    <h1 class="text-4xl font-bold mb-4">{{ msg }}</h1>
    <p class="text-gray-400">Sistema de Predicción Financiera Estocástica</p>
    <button class="mt-8 px-6 py-3 bg-green-500 hover:bg-green-600 rounded-lg font-semibold transition">
      Iniciar Simulación
    </button>
  </div>
</template>
