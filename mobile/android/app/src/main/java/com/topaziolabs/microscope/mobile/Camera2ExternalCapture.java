package com.topaziolabs.microscope.mobile;

import android.Manifest;
import android.app.Activity;
import android.content.Context;
import android.content.pm.PackageManager;
import android.hardware.camera2.CameraAccessException;
import android.hardware.camera2.CameraCaptureSession;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraDevice;
import android.hardware.camera2.CameraManager;
import android.hardware.camera2.CaptureRequest;
import android.media.Image;
import android.graphics.ImageFormat;
import android.media.ImageReader;
import android.os.Handler;
import android.os.HandlerThread;
import android.view.Surface;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;

/** Camera2-only bridge. It never claims raw USB interfaces or implements UVC. */
final class Camera2ExternalCapture {
    interface Listener {
        void onFrame(byte[] jpeg);
        void onStatus(String message);
        void onError(String message, Throwable error);
    }

    private final Activity activity;
    private final Listener listener;
    private final CameraManager manager;
    private HandlerThread thread;
    private Handler handler;
    private CameraDevice camera;
    private ImageReader reader;
    private CameraCaptureSession session;

    Camera2ExternalCapture(Activity activity, Listener listener) {
        this.activity = activity;
        this.listener = listener;
        this.manager = (CameraManager) activity.getSystemService(Context.CAMERA_SERVICE);
    }

    List<String> externalCameraIds() throws CameraAccessException {
        List<String> result = new ArrayList<>();
        if (manager == null) return result;
        for (String id : manager.getCameraIdList()) {
            CameraCharacteristics c = manager.getCameraCharacteristics(id);
            Integer facing = c.get(CameraCharacteristics.LENS_FACING);
            if (facing != null && facing == CameraCharacteristics.LENS_FACING_EXTERNAL) result.add(id);
        }
        return result;
    }

    void start(String cameraId) {
        if (activity.checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
            listener.onStatus("Permissão de câmera recusada; autorize antes de iniciar.");
            return;
        }
        if (manager == null) { listener.onStatus("Camera2 não disponível neste aparelho."); return; }
        thread = new HandlerThread("topazio-camera2");
        thread.start();
        handler = new Handler(thread.getLooper());
        reader = ImageReader.newInstance(640, 480, ImageFormat.JPEG, 2);
        reader.setOnImageAvailableListener(source -> {
            try (Image image = source.acquireLatestImage()) {
                if (image == null) return;
                Image.Plane plane = image.getPlanes()[0];
                byte[] jpeg = new byte[plane.getBuffer().remaining()];
                plane.getBuffer().get(jpeg);
                listener.onFrame(jpeg);
            }
        }, handler);
        try {
            manager.openCamera(cameraId, new CameraDevice.StateCallback() {
                @Override public void onOpened(CameraDevice opened) { camera = opened; createSession(); }
                @Override public void onDisconnected(CameraDevice disconnected) { listener.onStatus("Câmera externa desconectada."); stop(); }
                @Override public void onError(CameraDevice failed, int error) { listener.onError("Falha ao abrir câmera Camera2.", null); stop(); }
            }, handler);
        } catch (CameraAccessException error) { listener.onError("Camera2 recusou o acesso.", error); stop(); }
    }

    private void createSession() {
        try {
            List<Surface> outputs = new ArrayList<>(); outputs.add(reader.getSurface());
            camera.createCaptureSession(outputs, new CameraCaptureSession.StateCallback() {
                @Override public void onConfigured(CameraCaptureSession configured) {
                    session = configured;
                    try {
                        CaptureRequest.Builder request = camera.createCaptureRequest(CameraDevice.TEMPLATE_PREVIEW);
                        request.addTarget(reader.getSurface());
                        session.setRepeatingRequest(request.build(), null, handler);
                        listener.onStatus("Câmera externa Camera2 ativa.");
                    } catch (CameraAccessException error) { listener.onError("Falha ao iniciar preview Camera2.", error); }
                }
                @Override public void onConfigureFailed(CameraCaptureSession failed) { listener.onStatus("O dispositivo não expôs uma saída Camera2 compatível."); }
            }, handler);
        } catch (CameraAccessException error) { listener.onError("Falha ao configurar preview Camera2.", error); }
    }

    static void saveJpeg(byte[] jpeg, File destination) throws IOException {
        try (FileOutputStream output = new FileOutputStream(destination)) { output.write(jpeg); }
    }

    void stop() {
        if (session != null) { session.close(); session = null; }
        if (camera != null) { camera.close(); camera = null; }
        if (reader != null) { reader.close(); reader = null; }
        if (thread != null) { thread.quitSafely(); thread = null; handler = null; }
    }
}
