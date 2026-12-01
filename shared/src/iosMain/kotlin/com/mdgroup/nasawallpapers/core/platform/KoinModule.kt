package com.mdgroup.nasawallpapers.core.platform

import com.mdgroup.nasawallpapers.core.database.DriverFactory
import com.mdgroup.nasawallpapers.data.repositories.LocalWallpaperCatalog
import platform.Foundation.NSBundle
import platform.Foundation.NSURL
import com.mdgroup.nasawallpapers.sqldelight.Database
import org.koin.core.module.Module
import org.koin.dsl.module

actual val platformModule: Module = module {
    single {
        LocalWallpaperCatalog { name ->
            val path = requireNotNull(NSBundle.mainBundle.pathForResource(name, ofType = null, inDirectory = "mock-wallpapers"))
            requireNotNull(NSURL.fileURLWithPath(path).absoluteString)
        }
    }
    single<Database> { Database(createDriver()) }
}

fun createDriver() = DriverFactory().createDriver()