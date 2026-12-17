package com.emin.aqiapp

import android.app.Activity
import android.car.Car
import android.car.hardware.CarPropertyValue
import android.car.hardware.property.CarPropertyManager
import android.graphics.Color
import android.os.Bundle
import android.util.Log
import android.view.Gravity
import android.widget.TextView

class MainActivity : Activity() {

    private lateinit var label: TextView
    private var car: Car? = null
    private var propertyManager: CarPropertyManager? = null

    private val callback = object : CarPropertyManager.CarPropertyEventCallback {
        override fun onChangeEvent(value: CarPropertyValue<*>) {
            show(value.value as? Float)
        }

        override fun onErrorEvent(propertyId: Int, areaId: Int) {
            Log.e(TAG, "error for property $propertyId area $areaId")
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        label = TextView(this).apply {
            textSize = 64f
            gravity = Gravity.CENTER
            text = "Connecting..."
        }
        setContentView(label)

        car = Car.createCar(this, null, Car.CAR_WAIT_TIMEOUT_WAIT_FOREVER) { c, ready ->
            if (ready) {
                val pm = c.getCarManager(Car.PROPERTY_SERVICE) as CarPropertyManager
                propertyManager = pm
                pm.registerCallback(callback, CABIN_AQI, CarPropertyManager.SENSOR_RATE_ONCHANGE)
                try {
                    show(pm.getFloatProperty(CABIN_AQI, GLOBAL_AREA))
                } catch (e: Exception) {
                    Log.e(TAG, "initial read failed", e)
                }
            } else {
                propertyManager = null
            }
        }
    }

    private fun show(aqi: Float?) {
        runOnUiThread {
            if (aqi == null) {
                label.text = "AQI: n/a"
                return@runOnUiThread
            }
            label.text = "Cabin AQI\n%.0f".format(aqi)
            label.setTextColor(
                when {
                    aqi < 50f -> Color.GREEN
                    aqi < 100f -> Color.YELLOW
                    else -> Color.RED
                }
            )
        }
    }

    override fun onDestroy() {
        propertyManager?.unregisterCallback(callback)
        car?.disconnect()
        super.onDestroy()
    }

    companion object {
        private const val TAG = "EminAqiApp"
        private const val CABIN_AQI = 0x21600A01
        private const val GLOBAL_AREA = 0
    }
}
