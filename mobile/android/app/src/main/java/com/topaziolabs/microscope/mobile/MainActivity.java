package com.topaziolabs.microscope.mobile;

import android.app.Activity;
import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.os.Bundle;
import android.view.View;
import android.widget.Toast;
import android.hardware.usb.UsbDevice;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.List;

/**
 * Proof-of-viability only: synthetic frame rendering/export, without camera or USB access.
 */
public final class MainActivity extends Activity implements UsbUvcManager.Listener {
    private static final int WIDTH = 640;
    private static final int HEIGHT = 480;
    private UsbUvcManager usbUvcManager;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        usbUvcManager = new UsbUvcManager(this, this);
        usbUvcManager.start();
        Bitmap frame = createSyntheticFrame();
        setContentView(new SyntheticFrameView(this, frame));
        File exported = new File(getFilesDir(), "synthetic_frame.png");
        try {
            exportPng(frame, exported);
            Toast.makeText(this, "Frame sintético exportado", Toast.LENGTH_SHORT).show();
        } catch (IOException error) {
            throw new IllegalStateException("Falha ao exportar frame sintético", error);
        }
    }

    @Override protected void onDestroy() {
        if (usbUvcManager != null) usbUvcManager.stop();
        super.onDestroy();
    }

    @Override public void onDevicesChanged(List<UsbDevice> devices) {
        // Discovery is intentionally passive. The user must select a device
        // and call requestPermission() from the future camera screen.
    }

    @Override public void onPermissionResult(UsbDevice device, boolean granted) {
        Toast.makeText(this, granted ? "Permissão USB concedida" : "Permissão USB recusada", Toast.LENGTH_SHORT).show();
    }

    private static Bitmap createSyntheticFrame() {
        Bitmap bitmap = Bitmap.createBitmap(WIDTH, HEIGHT, Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(bitmap);
        canvas.drawColor(Color.rgb(18, 24, 31));
        Paint grid = new Paint(Paint.ANTI_ALIAS_FLAG);
        grid.setColor(Color.rgb(0, 188, 212));
        grid.setStrokeWidth(2f);
        for (int x = 0; x < WIDTH; x += 40) canvas.drawLine(x, 0, x, HEIGHT, grid);
        for (int y = 0; y < HEIGHT; y += 40) canvas.drawLine(0, y, WIDTH, y, grid);
        Paint gold = new Paint(Paint.ANTI_ALIAS_FLAG);
        gold.setColor(Color.rgb(236, 180, 65));
        gold.setStrokeWidth(7f);
        canvas.drawLine(80, 350, 560, 120, gold);
        Paint text = new Paint(Paint.ANTI_ALIAS_FLAG);
        text.setColor(Color.WHITE);
        text.setTextSize(28f);
        canvas.drawText("Topázio Microscope — synthetic frame", 36, 52, text);
        return bitmap;
    }

    private static void exportPng(Bitmap bitmap, File destination) throws IOException {
        try (FileOutputStream output = new FileOutputStream(destination)) {
            if (!bitmap.compress(Bitmap.CompressFormat.PNG, 100, output)) {
                throw new IOException("Bitmap.compress retornou falso");
            }
        }
    }

    private static final class SyntheticFrameView extends View {
        private final Bitmap bitmap;

        SyntheticFrameView(Context context, Bitmap bitmap) {
            super(context);
            this.bitmap = bitmap;
            setBackgroundColor(Color.rgb(10, 14, 18));
        }

        @Override
        protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            float scale = Math.min(getWidth() / (float) bitmap.getWidth(), getHeight() / (float) bitmap.getHeight());
            float left = (getWidth() - bitmap.getWidth() * scale) / 2f;
            float top = (getHeight() - bitmap.getHeight() * scale) / 2f;
            canvas.drawBitmap(bitmap, null, new android.graphics.RectF(left, top, left + bitmap.getWidth() * scale, top + bitmap.getHeight() * scale), null);
        }
    }
}
