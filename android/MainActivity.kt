// Minimal MainActivity.kt sample (paste into your Android project)
package com.example.kotakmonitor

import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import okhttp3.*
import org.json.JSONArray
import java.io.IOException

class MainActivity : AppCompatActivity() {
    private lateinit var recycler: RecyclerView
    private val client = OkHttpClient()
    private val backend = "https://YOUR_RENDER_URL/recent" // CHANGE THIS

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        recycler = findViewById(R.id.recycler)
        recycler.layoutManager = LinearLayoutManager(this)
        fetchLoop()
    }

    private fun fetchLoop() {
        val req = Request.Builder().url(backend).get().build()
        client.newCall(req).enqueue(object: Callback{
            override fun onFailure(call: Call, e: IOException) {
                e.printStackTrace()
                recycler.postDelayed({ fetchLoop() }, 5000)
            }
            override fun onResponse(call: Call, response: Response) {
                response.use {
                    if (!it.isSuccessful) return
                    val body = it.body?.string() ?: "[]"
                    val arr = JSONArray(body)
                    val list = mutableListOf<String>()
                    for (i in 0 until arr.length()) {
                        val obj = arr.getJSONObject(i)
                        val t = obj.optLong("time")
                        val order = obj.opt("order_resp")
                        list.add("${java.util.Date(t*1000)} → ${order}")
                    }
                    runOnUiThread {
                        recycler.adapter = SimpleAdapter(list)
                    }
                    recycler.postDelayed({ fetchLoop() }, 5000)
                }
            }
        })
    }
}
