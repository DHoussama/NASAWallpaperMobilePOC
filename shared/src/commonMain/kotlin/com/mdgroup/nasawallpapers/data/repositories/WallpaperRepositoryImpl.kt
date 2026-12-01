package com.mdgroup.nasawallpapers.data.repositories

import com.mdgroup.nasawallpapers.core.platform.Logger
import com.mdgroup.nasawallpapers.data.mappers.WallpaperMapper
import com.mdgroup.nasawallpapers.domain.models.DateModel
import com.mdgroup.nasawallpapers.domain.models.Result
import com.mdgroup.nasawallpapers.domain.models.WallpaperModel
import com.mdgroup.nasawallpapers.domain.repositories.WallpaperRepository
import com.mdgroup.nasawallpapers.sqldelight.Database
import com.mdgroup.nasawallpapers.sqldelight.WallpaperQueries
class WallpaperRepositoryImpl(private val catalog: LocalWallpaperCatalog, private val database: Database) : WallpaperRepository {

    private val queries: WallpaperQueries = database.wallpaperQueries

    override suspend fun fetch(date: DateModel): Result<WallpaperModel> {
        return Result.success(catalog.wallpaper(date))
    }

    override suspend fun fetch(from: DateModel, to: DateModel): Result<List<WallpaperModel>> {
        return Result.success(catalog.wallpapers(from, to))
    }

    override fun getAll(): List<WallpaperModel> =
        queries.selectAll().executeAsList().map { WallpaperMapper.entityToModel(it) }

    override fun getByDate(date: DateModel): WallpaperModel? {
        val result = queries.selectByDate(date.toString()).executeAsOneOrNull()
        return if (result != null) {
            Logger.d("Wallpaper by $date returned from database")
            WallpaperMapper.entityToModel(result)
        } else {
            return null
        }
    }

    override fun save(model: WallpaperModel) {
        queries.delete(model.date)
        queries.insert(
            model.copyright,
            model.date,
            model.explanation,
            model.hdurl ?: "",
            model.mediaType,
            model.serviceVersion,
            model.title ?: "",
            model.url,
            model.uri ?: ""
        )

        Logger.d("Wallpaper for date: ${model.date} SAVED")
    }

    override fun delete(date: DateModel) {
        queries.delete(date.toString())
    }

    override fun clear() {
        queries.clear()
    }
}