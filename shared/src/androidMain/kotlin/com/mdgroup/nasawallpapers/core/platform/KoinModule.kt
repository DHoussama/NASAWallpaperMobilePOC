package com.mdgroup.nasawallpapers.core.platform

import android.content.Context
import java.io.File
import com.mdgroup.nasawallpapers.data.repositories.LocalWallpaperCatalog
import com.mdgroup.nasawallpapers.core.database.DriverFactory
import com.mdgroup.nasawallpapers.sqldelight.Database
import org.koin.core.module.Module
import org.koin.dsl.module

actual val platformModule: Module = module {
    single {
        val context = get<Context>()
        LocalWallpaperCatalog { name ->
            val file = File(context.filesDir, "mock-wallpapers/$name")
            if (!file.exists()) {
                file.parentFile?.mkdirs()
                context.assets.open("mock-wallpapers/$name").use { input ->
                    file.outputStream().use { output -> input.copyTo(output) }
                }
            }
            file.toURI().toString()
        }
    }
    single<Database> { Database(createDriver(get<Context>())) }
}

fun createDriver(context: Context) = DriverFactory(context).createDriver()