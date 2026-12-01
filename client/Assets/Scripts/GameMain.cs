using cfg;
using UnityEngine;

public class GameMain : MonoBehaviour
{
    void Start()
    {
        ConfigManager.Instance.Init();

        Item item = ConfigManager.Instance.Tables.TbItem.Get(1001);
        Debug.Log(item.Id);
        Debug.Log(item.Name);
        Debug.Log(item.Desc);
        Debug.Log(item.Count);
    }
}
