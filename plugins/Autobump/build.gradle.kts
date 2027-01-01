import com.aliucord.gradle.repo.Author
import com.aliucord.gradle.repo.author

plugins {
    id("com.aliucord.plugins-repo")
}

version = "1.0.0"
description = "Automatically bump DISBOARD listings while Discord is open."

aliucord {
    author(Author("trustytrojan"))
}
