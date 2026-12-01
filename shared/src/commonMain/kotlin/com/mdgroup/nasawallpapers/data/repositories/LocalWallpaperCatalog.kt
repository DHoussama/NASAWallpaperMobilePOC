package com.mdgroup.nasawallpapers.data.repositories

import com.mdgroup.nasawallpapers.domain.models.DateModel
import com.mdgroup.nasawallpapers.domain.models.WallpaperModel
import kotlinx.datetime.LocalDate

/** Offline demo content, not actual NASA APOD observations. */
class LocalWallpaperCatalog(private val imageUrl: (String) -> String) {
    private val titles = listOf("Amber Planet", "Blue Horizon", "Violet World", "Emerald Orbit")

    fun wallpaper(date: DateModel): WallpaperModel {
        val day = LocalDate(date.year, date.month, date.day).toEpochDays()
        val index = ((day % titles.size) + titles.size) % titles.size
        val url = imageUrl("space-$index.png")
        return WallpaperModel(
            copyright = "Original procedural demo artwork — not a NASA photograph",
            date = date.toString(),
            explanation = "An illustrated planet against a star field. This bundled mock wallpaper " +
                "works entirely offline. Dates select one of four repeatable demo images; " +
                "they do not represent real astronomical observations.",
            hdurl = url,
            mediaType = "image",
            serviceVersion = "local-v1",
            title = titles[index],
            url = url
        )
    }

    fun wallpapers(from: DateModel, to: DateModel): List<WallpaperModel> {
        val first = LocalDate(from.year, from.month, from.day).toEpochDays()
        val last = LocalDate(to.year, to.month, to.day).toEpochDays()
        require(first <= last) { "Start date must not follow end date" }
        return (last downTo first).map { epoch ->
            val date = LocalDate.fromEpochDays(epoch)
            wallpaper(DateModel(date.year, date.monthNumber, date.dayOfMonth))
        }
    }
}