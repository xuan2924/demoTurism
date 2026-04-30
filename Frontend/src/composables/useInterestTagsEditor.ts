import { computed, ref, shallowRef } from 'vue'

import {
  INTEREST_TAG_CANDIDATES,
  addInterestTags,
  getCurrentUserFromStorage,
  removeInterestTags,
  type AuthUserInfo,
} from '../utils/auth-api'

function dedupeTags(tags: string[]): string[] {
  return Array.from(new Set(tags))
}

export function useInterestTagsEditor() {
  const currentUser = ref<AuthUserInfo | null>(getCurrentUserFromStorage())
  const selectedTags = ref<string[]>(dedupeTags(currentUser.value?.tag ?? []))
  const saving = shallowRef(false)

  const originalTags = computed(() => dedupeTags(currentUser.value?.tag ?? []))
  const selectedTagSet = computed(() => new Set(selectedTags.value))
  const selectedCountText = computed(() => `${selectedTags.value.length}/${INTEREST_TAG_CANDIDATES.length}`)
  const hasChanges = computed(() => {
    if (selectedTags.value.length !== originalTags.value.length) {
      return true
    }
    return selectedTags.value.some((tag, index) => tag !== originalTags.value[index])
  })

  function syncFromStorage(): void {
    currentUser.value = getCurrentUserFromStorage()
    selectedTags.value = dedupeTags(currentUser.value?.tag ?? [])
  }

  function isSelected(tag: string): boolean {
    return selectedTagSet.value.has(tag)
  }

  function toggleTag(tag: string): void {
    if (saving.value) {
      return
    }
    if (selectedTagSet.value.has(tag)) {
      selectedTags.value = selectedTags.value.filter((item) => item !== tag)
      return
    }
    selectedTags.value = [...selectedTags.value, tag]
  }

  function resetSelection(): void {
    selectedTags.value = [...originalTags.value]
  }

  async function save(): Promise<AuthUserInfo> {
    if (!currentUser.value) {
      throw new Error('请先登录')
    }
    if (!hasChanges.value) {
      return currentUser.value
    }

    const additions = selectedTags.value.filter((tag) => !originalTags.value.includes(tag))
    const removals = originalTags.value.filter((tag) => !selectedTagSet.value.has(tag))

    saving.value = true
    try {
      let nextUser = currentUser.value
      if (additions.length) {
        nextUser = await addInterestTags(additions)
      }
      if (removals.length) {
        nextUser = await removeInterestTags(removals)
      }
      currentUser.value = nextUser
      selectedTags.value = dedupeTags(nextUser.tag)
      return nextUser
    } finally {
      saving.value = false
    }
  }

  return {
    currentUser,
    saving,
    tagCandidates: INTEREST_TAG_CANDIDATES,
    selectedTags,
    selectedCountText,
    hasChanges,
    isSelected,
    resetSelection,
    save,
    syncFromStorage,
    toggleTag,
  }
}
