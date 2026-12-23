package py.edu.fiuna.arturito

import android.net.wifi.WifiManager
import android.os.Build
import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.runtime.*
import androidx.core.view.WindowCompat
import py.edu.fiuna.arturito.ui.RobotApp
import py.edu.fiuna.arturito.ui.theme.ArturitoTheme

class MainActivity : ComponentActivity() {
    // 22/12: el wifi del celular se dormía entre avisos (570 ms de demora hasta el router) y cortaba el homing
    private val wifiLock by lazy {
        @Suppress("DEPRECATION")
        val mode = if (Build.VERSION.SDK_INT >= 29) WifiManager.WIFI_MODE_FULL_LOW_LATENCY
            else WifiManager.WIFI_MODE_FULL_HIGH_PERF
        (applicationContext.getSystemService(WIFI_SERVICE) as WifiManager).createWifiLock(mode, "arturito:mando")
            .apply { setReferenceCounted(false) }
    }

    override fun onStart() {
        super.onStart()
        wifiLock.acquire()
    }

    override fun onStop() {
        wifiLock.release()
        super.onStop()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        // 1/12: pantalla siempre encendida con la app abierta (HyperOS limita la suspensión a 10 min; al apagarse, la
        // pausa suelta el mando y corta la tarea). Al salir de la app o bloquearla a mano, se apaga como siempre.
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        val appearance = getSharedPreferences("appearance", MODE_PRIVATE)
        setContent {
            var selected by remember { mutableStateOf(appearance.getString("theme", null)) }
            val dark = selected?.let { it == "dark" } ?: isSystemInDarkTheme()
            SideEffect {
                WindowCompat.getInsetsController(window, window.decorView).apply {
                    isAppearanceLightStatusBars = !dark
                    isAppearanceLightNavigationBars = !dark
                }
            }
            ArturitoTheme(dark) {
                RobotApp(dark = dark, onToggleTheme = {
                    selected = if (dark) "light" else "dark"
                    appearance.edit().putString("theme", selected).apply()
                })
            }
        }
    }
}
