import UIKit

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
    var window: UIWindow?

    func application(_ application: UIApplication,
                     didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]? = nil) -> Bool {
        let window = UIWindow(frame: UIScreen.main.bounds)
        window.rootViewController = SyntheticViewController()
        self.window = window
        window.makeKeyAndVisible()
        return true
    }
}

final class SyntheticViewController: UIViewController {
    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = UIColor(red: 0.04, green: 0.055, blue: 0.07, alpha: 1)

        let image = makeSyntheticFrame()
        let imageView = UIImageView(image: image)
        imageView.contentMode = .scaleAspectFit
        imageView.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(imageView)
        NSLayoutConstraint.activate([
            imageView.leadingAnchor.constraint(equalTo: view.leadingAnchor, constant: 16),
            imageView.trailingAnchor.constraint(equalTo: view.trailingAnchor, constant: -16),
            imageView.topAnchor.constraint(equalTo: view.safeAreaLayoutGuide.topAnchor, constant: 16),
            imageView.bottomAnchor.constraint(equalTo: view.safeAreaLayoutGuide.bottomAnchor, constant: -16)
        ])
        save(image: image)
    }

    private func makeSyntheticFrame() -> UIImage {
        let size = CGSize(width: 640, height: 480)
        return UIGraphicsImageRenderer(size: size).image { context in
            let canvas = context.cgContext
            canvas.setFillColor(UIColor(red: 0.07, green: 0.095, blue: 0.12, alpha: 1).cgColor)
            canvas.fill(CGRect(origin: .zero, size: size))
            canvas.setStrokeColor(UIColor(red: 0, green: 0.74, blue: 0.83, alpha: 1).cgColor)
            canvas.setLineWidth(2)
            stride(from: 0, through: 640, by: 40).forEach { x in
                canvas.move(to: CGPoint(x: x, y: 0)); canvas.addLine(to: CGPoint(x: x, y: 480))
            }
            stride(from: 0, through: 480, by: 40).forEach { y in
                canvas.move(to: CGPoint(x: 0, y: y)); canvas.addLine(to: CGPoint(x: 640, y: y))
            }
            canvas.strokePath()
            canvas.setStrokeColor(UIColor(red: 0.93, green: 0.71, blue: 0.25, alpha: 1).cgColor)
            canvas.setLineWidth(7)
            canvas.move(to: CGPoint(x: 80, y: 350)); canvas.addLine(to: CGPoint(x: 560, y: 120)); canvas.strokePath()
            let attributes: [NSAttributedString.Key: Any] = [.foregroundColor: UIColor.white, .font: UIFont.systemFont(ofSize: 24)]
            ("Topázio Microscope — synthetic frame" as NSString).draw(at: CGPoint(x: 36, y: 24), withAttributes: attributes)
        }
    }

    private func save(image: UIImage) {
        guard let data = image.pngData() else { return }
        let destination = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
            .appendingPathComponent("synthetic_frame.png")
        try? data.write(to: destination, options: .atomic)
    }
}
