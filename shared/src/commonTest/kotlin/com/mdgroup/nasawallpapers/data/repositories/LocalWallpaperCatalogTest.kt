package com.mdgroup.nasawallpapers.data.repositories

import com.mdgroup.nasawallpapers.domain.models.DateModel
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFailsWith
import kotlin.test.assertTrue

class LocalWallpaperCatalogTest {
    private val catalog = LocalWallpaperCatalog { "file:///fixtures/$it" }

    @Test
    fun datesAreStableAndImagesAreLocal() {
        val date = DateModel(2026, 11, 30)
        val item = catalog.wallpaper(date)
        assertEquals(item, catalog.wallpaper(date))
        assertEquals("2026-11-30", item.date)
        assertTrue(item.hdurl.startsWith("file:///fixtures/space-"))
        assertEquals(item.url, item.hdurl)
        assertEquals(null, item.uri) // A bundled image is not a saved bookmark.
    }

    @Test
    fun rangesAreInclusiveDescendingAndCrossLeapDays() {
        val items = catalog.wallpapers(DateModel(2024, 2, 28), DateModel(2024, 3, 1))
        assertEquals(listOf("2024-03-01", "2024-02-29", "2024-02-28"), items.map { it.date })
        assertEquals(3, items.map { it.url }.distinct().size)
    }

    @Test
    fun singleDayAndInvalidRanges() {
        val date = DateModel(2026, 11, 30)
        assertEquals(1, catalog.wallpapers(date, date).size)
        assertFailsWith<IllegalArgumentException> {
            catalog.wallpapers(date, DateModel(2026, 11, 29))
        }
    }
}